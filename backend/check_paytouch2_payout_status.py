#!/usr/bin/env python3
"""
PayTouch2 Payout Status Checker and Callback Forwarder

This script:
1. Fetches today's PayTouch2 payout transactions for all merchants
2. Checks status from PayTouch2 API for pending/initiated transactions
3. Updates transaction status in database
4. Forwards callbacks to merchant callback URLs
5. Handles wallet deductions for successful payouts

Usage:
    python3 check_paytouch2_payout_status.py [--date YYYY-MM-DD] [--merchant-id MERCHANT_ID] [--dry-run]
    
Examples:
    # Check today's transactions for all merchants
    python3 check_paytouch2_payout_status.py
    
    # Check specific date
    python3 check_paytouch2_payout_status.py --date 2026-04-02
    
    # Check specific merchant
    python3 check_paytouch2_payout_status.py --merchant-id M123
    
    # Dry run (no updates)
    python3 check_paytouch2_payout_status.py --dry-run
"""

import sys
import os
import argparse
from datetime import datetime, timedelta
import json
import requests
from database import get_db_connection
from paytouch2_service import paytouch2_service
from callback_forwarder import forward_payout_callback
from wallet_service import WalletService

class PayTouch2StatusChecker:
    def __init__(self, dry_run=False):
        self.dry_run = dry_run
        self.wallet_service = WalletService()
        self.stats = {
            'total_checked': 0,
            'success_count': 0,
            'failed_count': 0,
            'pending_count': 0,
            'updated_count': 0,
            'callback_sent': 0,
            'callback_failed': 0,
            'wallet_debited': 0,
            'errors': []
        }
    
    def get_pending_payouts(self, date_str=None, merchant_id=None):
        """
        Get pending/initiated PayTouch2 payouts for checking
        
        Args:
            date_str: Date in YYYY-MM-DD format (default: today)
            merchant_id: Specific merchant ID (optional)
        
        Returns:
            list: List of transactions to check
        """
        conn = get_db_connection()
        if not conn:
            print("❌ Database connection failed")
            return []
        
        try:
            with conn.cursor() as cursor:
                # Build query
                query = """
                    SELECT 
                        txn_id,
                        reference_id,
                        pg_txn_id,
                        merchant_id,
                        admin_id,
                        amount,
                        net_amount,
                        charge_amount,
                        status,
                        callback_url,
                        bene_name,
                        bene_mobile,
                        bene_email,
                        account_no,
                        ifsc_code,
                        vpa,
                        created_at
                    FROM payout_transactions
                    WHERE pg_partner = 'Paytouch2'
                    AND status IN ('QUEUED', 'INITIATED', 'INPROCESS')
                """
                
                params = []
                
                # Add date filter
                if date_str:
                    query += " AND DATE(CONVERT_TZ(created_at, '+00:00', '+05:30')) = %s"
                    params.append(date_str)
                else:
                    # Default to today (IST)
                    query += " AND DATE(CONVERT_TZ(created_at, '+00:00', '+05:30')) = CURDATE()"
                
                # Add merchant filter
                if merchant_id:
                    query += " AND merchant_id = %s"
                    params.append(merchant_id)
                
                query += " ORDER BY created_at ASC"
                
                cursor.execute(query, tuple(params) if params else None)
                transactions = cursor.fetchall()
                
                print(f"📊 Found {len(transactions)} pending PayTouch2 payouts to check")
                return transactions
        
        except Exception as e:
            print(f"❌ Error fetching pending payouts: {e}")
            import traceback
            traceback.print_exc()
            return []
        
        finally:
            conn.close()
    
    def check_transaction_status(self, txn):
        """
        Check status of a single transaction from PayTouch2
        
        Args:
            txn: Transaction record
        
        Returns:
            dict: Status check result
        """
        try:
            print(f"\n{'='*80}")
            print(f"🔍 Checking Transaction: {txn['txn_id']}")
            print(f"   Reference ID: {txn['reference_id']}")
            print(f"   PG Txn ID: {txn['pg_txn_id']}")
            print(f"   Current Status: {txn['status']}")
            print(f"   Merchant: {txn['merchant_id']}")
            print(f"   Amount: ₹{txn['amount']:.2f}")
            
            # Check status from PayTouch2
            status_result = paytouch2_service.check_payout_status(
                transaction_id=txn['pg_txn_id'],
                external_ref=txn['reference_id']
            )
            
            if not status_result['success']:
                print(f"⚠️  Status check failed: {status_result['message']}")
                self.stats['errors'].append({
                    'txn_id': txn['txn_id'],
                    'error': status_result['message']
                })
                return None
            
            new_status = status_result['status']
            utr = status_result.get('utr')
            message = status_result.get('message', '')
            
            print(f"✅ PayTouch2 Status: {new_status}")
            if utr:
                print(f"   UTR: {utr}")
            
            # Check if status changed
            if new_status == txn['status']:
                print(f"ℹ️  Status unchanged: {new_status}")
                self.stats['pending_count'] += 1
                return None
            
            print(f"🔄 Status changed: {txn['status']} → {new_status}")
            
            return {
                'txn': txn,
                'new_status': new_status,
                'utr': utr,
                'message': message
            }
        
        except Exception as e:
            print(f"❌ Error checking transaction {txn['txn_id']}: {e}")
            import traceback
            traceback.print_exc()
            self.stats['errors'].append({
                'txn_id': txn['txn_id'],
                'error': str(e)
            })
            return None
    
    def update_transaction_status(self, update_data):
        """
        Update transaction status in database
        
        Args:
            update_data: Dictionary with transaction and new status
        
        Returns:
            bool: Success status
        """
        if self.dry_run:
            print(f"🔸 DRY RUN: Would update {update_data['txn']['txn_id']} to {update_data['new_status']}")
            return True
        
        conn = get_db_connection()
        if not conn:
            print("❌ Database connection failed")
            return False
        
        try:
            with conn.cursor() as cursor:
                txn = update_data['txn']
                new_status = update_data['new_status']
                utr = update_data['utr']
                message = update_data['message']
                
                # Update transaction
                update_query = """
                    UPDATE payout_transactions
                    SET 
                        status = %s,
                        utr = %s,
                        error_message = %s,
                        completed_at = NOW()
                    WHERE txn_id = %s
                """
                
                cursor.execute(update_query, (
                    new_status,
                    utr,
                    message if new_status == 'FAILED' else None,
                    txn['txn_id']
                ))
                
                conn.commit()
                
                print(f"✅ Database updated: {txn['txn_id']} → {new_status}")
                self.stats['updated_count'] += 1
                
                # Handle wallet deduction for SUCCESS
                if new_status == 'SUCCESS' and txn['merchant_id']:
                    self.handle_wallet_deduction(cursor, conn, txn)
                
                return True
        
        except Exception as e:
            conn.rollback()
            print(f"❌ Error updating transaction: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        finally:
            conn.close()
    
    def handle_wallet_deduction(self, cursor, conn, txn):
        """
        Handle wallet deduction for successful payout
        
        Args:
            cursor: Database cursor
            conn: Database connection
            txn: Transaction record
        """
        try:
            print(f"💰 Checking wallet deduction for {txn['txn_id']}")
            
            # Check if wallet was already deducted
            cursor.execute("""
                SELECT txn_id FROM merchant_wallet_transactions
                WHERE reference_id = %s AND txn_type = 'DEBIT'
            """, (txn['txn_id'],))
            
            wallet_already_deducted = cursor.fetchone()
            
            if wallet_already_deducted:
                print(f"ℹ️  Wallet already deducted - skipping")
                return
            
            if self.dry_run:
                print(f"🔸 DRY RUN: Would debit ₹{txn['amount']:.2f} from merchant wallet")
                return
            
            # Debit merchant settled wallet
            total_deduction = float(txn['amount'])
            
            print(f"💸 Debiting settled wallet: ₹{total_deduction:.2f} (Net: ₹{txn['net_amount']:.2f} + Charges: ₹{txn['charge_amount']:.2f})")
            
            debit_result = self.wallet_service.debit_merchant_wallet(
                merchant_id=txn['merchant_id'],
                amount=total_deduction,
                description=f"Payout: ₹{txn['net_amount']:.2f} + Charges: ₹{txn['charge_amount']:.2f}",
                reference_id=txn['txn_id']
            )
            
            if debit_result['success']:
                print(f"✅ WALLET DEBITED - Balance: ₹{debit_result['balance_before']:.2f} → ₹{debit_result['balance_after']:.2f}")
                self.stats['wallet_debited'] += 1
            else:
                print(f"❌ WALLET DEBIT FAILED: {debit_result['message']}")
                # Mark transaction as failed if wallet debit fails
                cursor.execute("""
                    UPDATE payout_transactions
                    SET status = 'FAILED', error_message = %s
                    WHERE txn_id = %s
                """, (f"Wallet debit failed: {debit_result['message']}", txn['txn_id']))
                conn.commit()
        
        except Exception as e:
            print(f"❌ Error handling wallet deduction: {e}")
            import traceback
            traceback.print_exc()
    
    def forward_callback(self, update_data):
        """
        Forward callback to merchant URL
        
        Args:
            update_data: Dictionary with transaction and new status
        
        Returns:
            bool: Success status
        """
        txn = update_data['txn']
        new_status = update_data['new_status']
        utr = update_data['utr']
        message = update_data['message']
        
        if not txn['callback_url']:
            print(f"ℹ️  No callback URL for {txn['txn_id']}")
            return False
        
        if self.dry_run:
            print(f"🔸 DRY RUN: Would send callback to {txn['callback_url']}")
            return True
        
        # Prepare callback data
        callback_data = {
            'txn_id': txn['txn_id'],
            'order_id': txn['reference_id'],
            'reference_id': txn['reference_id'],
            'merchant_id': txn['merchant_id'],
            'amount': float(txn['net_amount']),
            'charge_amount': float(txn['charge_amount']),
            'total_amount': float(txn['amount']),
            'status': new_status,
            'utr': utr,
            'message': message,
            'bene_name': txn['bene_name'],
            'bene_mobile': txn['bene_mobile'],
            'bene_email': txn['bene_email'],
            'account_no': txn['account_no'],
            'ifsc_code': txn['ifsc_code'],
            'vpa': txn['vpa'],
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"📤 Forwarding callback to: {txn['callback_url']}")
        
        # Forward callback
        result = forward_payout_callback(
            txn_id=txn['txn_id'],
            merchant_id=txn['merchant_id'],
            callback_url=txn['callback_url'],
            callback_data=callback_data
        )
        
        if result['success']:
            print(f"✅ Callback sent successfully (HTTP {result['status_code']})")
            self.stats['callback_sent'] += 1
            return True
        else:
            print(f"❌ Callback failed: {result['message']}")
            self.stats['callback_failed'] += 1
            return False
    
    def run(self, date_str=None, merchant_id=None):
        """
        Main execution method
        
        Args:
            date_str: Date in YYYY-MM-DD format
            merchant_id: Specific merchant ID
        """
        print("="*80)
        print("🚀 PayTouch2 Payout Status Checker")
        print("="*80)
        
        if self.dry_run:
            print("⚠️  DRY RUN MODE - No changes will be made")
        
        if date_str:
            print(f"📅 Date: {date_str}")
        else:
            print(f"📅 Date: Today ({datetime.now().strftime('%Y-%m-%d')})")
        
        if merchant_id:
            print(f"👤 Merchant: {merchant_id}")
        else:
            print(f"👥 Checking all merchants")
        
        print("="*80)
        
        # Get pending payouts
        transactions = self.get_pending_payouts(date_str, merchant_id)
        
        if not transactions:
            print("\n✅ No pending transactions to check")
            return
        
        self.stats['total_checked'] = len(transactions)
        
        # Check each transaction
        updates_to_process = []
        
        for txn in transactions:
            update_data = self.check_transaction_status(txn)
            
            if update_data:
                updates_to_process.append(update_data)
                
                # Track status counts
                if update_data['new_status'] == 'SUCCESS':
                    self.stats['success_count'] += 1
                elif update_data['new_status'] == 'FAILED':
                    self.stats['failed_count'] += 1
        
        # Process updates
        print(f"\n{'='*80}")
        print(f"📝 Processing {len(updates_to_process)} status updates")
        print(f"{'='*80}")
        
        for update_data in updates_to_process:
            # Update database
            if self.update_transaction_status(update_data):
                # Forward callback
                self.forward_callback(update_data)
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print execution summary"""
        print(f"\n{'='*80}")
        print("📊 EXECUTION SUMMARY")
        print(f"{'='*80}")
        print(f"Total Checked:       {self.stats['total_checked']}")
        print(f"Status Updated:      {self.stats['updated_count']}")
        print(f"  ✅ Success:        {self.stats['success_count']}")
        print(f"  ❌ Failed:         {self.stats['failed_count']}")
        print(f"  ⏳ Still Pending:  {self.stats['pending_count']}")
        print(f"Callbacks Sent:      {self.stats['callback_sent']}")
        print(f"Callbacks Failed:    {self.stats['callback_failed']}")
        print(f"Wallets Debited:     {self.stats['wallet_debited']}")
        
        if self.stats['errors']:
            print(f"\n⚠️  Errors ({len(self.stats['errors'])}):")
            for error in self.stats['errors'][:10]:  # Show first 10 errors
                print(f"   - {error['txn_id']}: {error['error']}")
        
        print(f"{'='*80}\n")


def main():
    parser = argparse.ArgumentParser(
        description='Check PayTouch2 payout status and forward callbacks',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Check today's transactions
  python3 check_paytouch2_payout_status.py
  
  # Check specific date
  python3 check_paytouch2_payout_status.py --date 2026-04-02
  
  # Check specific merchant
  python3 check_paytouch2_payout_status.py --merchant-id M123
  
  # Dry run (no updates)
  python3 check_paytouch2_payout_status.py --dry-run
        """
    )
    
    parser.add_argument(
        '--date',
        type=str,
        help='Date to check (YYYY-MM-DD format). Default: today'
    )
    
    parser.add_argument(
        '--merchant-id',
        type=str,
        help='Specific merchant ID to check. Default: all merchants'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Dry run mode - check status but do not update database or send callbacks'
    )
    
    args = parser.parse_args()
    
    # Validate date format if provided
    if args.date:
        try:
            datetime.strptime(args.date, '%Y-%m-%d')
        except ValueError:
            print("❌ Error: Invalid date format. Use YYYY-MM-DD")
            sys.exit(1)
    
    # Run checker
    checker = PayTouch2StatusChecker(dry_run=args.dry_run)
    checker.run(date_str=args.date, merchant_id=args.merchant_id)


if __name__ == '__main__':
    main()
