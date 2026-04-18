#!/usr/bin/env python3
"""
PayTouch2 Payout Status Sync from Callback Logs

This script:
1. Checks callback_logs table for PayTouch2 callbacks received
2. Identifies transactions where callback was received but status not updated
3. Updates transaction status based on callback data
4. Forwards callbacks to merchant URLs if not already sent
5. Handles wallet deductions for successful payouts

Usage:
    python3 sync_paytouch2_status_from_callbacks.py [--date YYYY-MM-DD] [--merchant-id MERCHANT_ID] [--dry-run]
"""

import sys
import os
import argparse
from datetime import datetime, timedelta
import json
import requests
from database import get_db_connection
from callback_forwarder import forward_payout_callback
from wallet_service import WalletService

class PayTouch2CallbackSyncer:
    def __init__(self, dry_run=False):
        self.dry_run = dry_run
        self.wallet_service = WalletService()
        self.stats = {
            'total_checked': 0,
            'callbacks_found': 0,
            'success_count': 0,
            'failed_count': 0,
            'updated_count': 0,
            'merchant_callback_sent': 0,
            'merchant_callback_failed': 0,
            'wallet_debited': 0,
            'errors': []
        }
    
    def get_pending_payouts_with_callbacks(self, date_str=None, merchant_id=None):
        """
        Get pending PayTouch2 payouts that have received callbacks
        
        Args:
            date_str: Date in YYYY-MM-DD format (default: today)
            merchant_id: Specific merchant ID (optional)
        
        Returns:
            list: List of transactions with callback data
        """
        conn = get_db_connection()
        if not conn:
            print("❌ Database connection failed")
            return []
        
        try:
            with conn.cursor() as cursor:
                # Find pending transactions that have callbacks in callback_logs
                query = """
                    SELECT 
                        pt.txn_id,
                        pt.reference_id,
                        pt.pg_txn_id,
                        pt.merchant_id,
                        pt.admin_id,
                        pt.amount,
                        pt.net_amount,
                        pt.charge_amount,
                        pt.status as current_status,
                        pt.callback_url as merchant_callback_url,
                        pt.bene_name,
                        pt.bene_mobile,
                        pt.bene_email,
                        pt.account_no,
                        pt.ifsc_code,
                        pt.vpa,
                        pt.created_at,
                        cl.request_data as callback_data,
                        cl.created_at as callback_received_at
                    FROM payout_transactions pt
                    INNER JOIN callback_logs cl ON pt.txn_id = cl.txn_id
                    WHERE pt.pg_partner = 'Paytouch2'
                    AND pt.status IN ('QUEUED', 'INITIATED', 'INPROCESS')
                    AND cl.callback_url LIKE '%/paytouch2/callback%'
                """
                
                params = []
                
                # Add date filter
                if date_str:
                    query += " AND DATE(CONVERT_TZ(pt.created_at, '+00:00', '+05:30')) = %s"
                    params.append(date_str)
                else:
                    # Default to today (IST)
                    query += " AND DATE(CONVERT_TZ(pt.created_at, '+00:00', '+05:30')) = CURDATE()"
                
                # Add merchant filter
                if merchant_id:
                    query += " AND pt.merchant_id = %s"
                    params.append(merchant_id)
                
                query += " ORDER BY pt.created_at ASC"
                
                cursor.execute(query, tuple(params) if params else None)
                transactions = cursor.fetchall()
                
                print(f"📊 Found {len(transactions)} pending PayTouch2 payouts with callbacks received")
                return transactions
        
        except Exception as e:
            print(f"❌ Error fetching pending payouts: {e}")
            import traceback
            traceback.print_exc()
            return []
        
        finally:
            conn.close()
    
    def parse_callback_data(self, callback_data_str):
        """
        Parse callback data from JSON string
        
        Args:
            callback_data_str: JSON string from callback_logs
        
        Returns:
            dict: Parsed callback data
        """
        try:
            return json.loads(callback_data_str)
        except Exception as e:
            print(f"⚠️  Error parsing callback data: {e}")
            return {}
    
    def extract_status_from_callback(self, callback_data):
        """
        Extract status from callback data
        
        Args:
            callback_data: Parsed callback data
        
        Returns:
            tuple: (status, utr, message)
        """
        status = callback_data.get('status', 'PENDING')
        utr = (
            callback_data.get('utr_no') or
            callback_data.get('utr') or
            callback_data.get('bank_ref_no') or
            callback_data.get('bankRefNo') or
            callback_data.get('bank_reference_number') or
            callback_data.get('rrn') or
            callback_data.get('reference_number') or
            callback_data.get('utr_number')
        )
        message = callback_data.get('message', '')
        
        # Map PayTouch2 status to our status
        status_map = {
            'SUCCESS': 'SUCCESS',
            'PENDING': 'QUEUED',
            'FAILED': 'FAILED',
            'PROCESSING': 'INPROCESS'
        }
        mapped_status = status_map.get(status.upper(), 'QUEUED')
        
        return mapped_status, utr, message
    
    def process_transaction(self, txn):
        """
        Process a single transaction with callback data
        
        Args:
            txn: Transaction record with callback data
        
        Returns:
            dict: Processing result
        """
        try:
            print(f"\n{'='*80}")
            print(f"🔍 Processing Transaction: {txn['txn_id']}")
            print(f"   Reference ID: {txn['reference_id']}")
            print(f"   Current Status: {txn['current_status']}")
            print(f"   Merchant: {txn['merchant_id']}")
            print(f"   Amount: ₹{txn['amount']:.2f}")
            print(f"   Callback Received: {txn['callback_received_at']}")
            
            # Parse callback data
            callback_data = self.parse_callback_data(txn['callback_data'])
            
            if not callback_data:
                print(f"⚠️  Could not parse callback data")
                self.stats['errors'].append({
                    'txn_id': txn['txn_id'],
                    'error': 'Could not parse callback data'
                })
                return None
            
            # Extract status from callback
            new_status, utr, message = self.extract_status_from_callback(callback_data)
            
            print(f"✅ Callback Status: {new_status}")
            if utr:
                print(f"   UTR: {utr}")
            if message:
                print(f"   Message: {message}")
            
            # Check if status changed
            if new_status == txn['current_status']:
                print(f"ℹ️  Status unchanged: {new_status}")
                return None
            
            print(f"🔄 Status needs update: {txn['current_status']} → {new_status}")
            
            return {
                'txn': txn,
                'new_status': new_status,
                'utr': utr,
                'message': message,
                'callback_data': callback_data
            }
        
        except Exception as e:
            print(f"❌ Error processing transaction {txn['txn_id']}: {e}")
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
                
                # Track status counts
                if new_status == 'SUCCESS':
                    self.stats['success_count'] += 1
                elif new_status == 'FAILED':
                    self.stats['failed_count'] += 1
                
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
    
    def forward_merchant_callback(self, update_data):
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
        
        if not txn['merchant_callback_url']:
            print(f"ℹ️  No merchant callback URL for {txn['txn_id']}")
            return False
        
        if self.dry_run:
            print(f"🔸 DRY RUN: Would send callback to {txn['merchant_callback_url']}")
            return True
        
        # Check if merchant callback already sent
        conn = get_db_connection()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        SELECT txn_id FROM callback_logs
                        WHERE txn_id = %s 
                        AND callback_url = %s
                        AND response_code > 0
                    """, (txn['txn_id'], txn['merchant_callback_url']))
                    
                    already_sent = cursor.fetchone()
                    
                    if already_sent:
                        print(f"ℹ️  Merchant callback already sent for {txn['txn_id']}")
                        return True
            finally:
                conn.close()
        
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
        
        print(f"📤 Forwarding callback to merchant: {txn['merchant_callback_url']}")
        
        # Forward callback
        result = forward_payout_callback(
            txn_id=txn['txn_id'],
            merchant_id=txn['merchant_id'],
            callback_url=txn['merchant_callback_url'],
            callback_data=callback_data
        )
        
        if result['success']:
            print(f"✅ Merchant callback sent successfully (HTTP {result['status_code']})")
            self.stats['merchant_callback_sent'] += 1
            return True
        else:
            print(f"❌ Merchant callback failed: {result['message']}")
            self.stats['merchant_callback_failed'] += 1
            return False
    
    def run(self, date_str=None, merchant_id=None):
        """
        Main execution method
        
        Args:
            date_str: Date in YYYY-MM-DD format
            merchant_id: Specific merchant ID
        """
        print("="*80)
        print("🚀 PayTouch2 Status Sync from Callback Logs")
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
        
        # Get pending payouts with callbacks
        transactions = self.get_pending_payouts_with_callbacks(date_str, merchant_id)
        
        if not transactions:
            print("\n✅ No pending transactions with callbacks found")
            return
        
        self.stats['total_checked'] = len(transactions)
        self.stats['callbacks_found'] = len(transactions)
        
        # Process each transaction
        updates_to_process = []
        
        for txn in transactions:
            update_data = self.process_transaction(txn)
            
            if update_data:
                updates_to_process.append(update_data)
        
        # Process updates
        print(f"\n{'='*80}")
        print(f"📝 Processing {len(updates_to_process)} status updates")
        print(f"{'='*80}")
        
        for update_data in updates_to_process:
            # Update database
            if self.update_transaction_status(update_data):
                # Forward merchant callback
                self.forward_merchant_callback(update_data)
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print execution summary"""
        print(f"\n{'='*80}")
        print("📊 EXECUTION SUMMARY")
        print(f"{'='*80}")
        print(f"Total Checked:           {self.stats['total_checked']}")
        print(f"Callbacks Found:         {self.stats['callbacks_found']}")
        print(f"Status Updated:          {self.stats['updated_count']}")
        print(f"  ✅ Success:            {self.stats['success_count']}")
        print(f"  ❌ Failed:             {self.stats['failed_count']}")
        print(f"Merchant Callbacks Sent: {self.stats['merchant_callback_sent']}")
        print(f"Merchant Callbacks Failed: {self.stats['merchant_callback_failed']}")
        print(f"Wallets Debited:         {self.stats['wallet_debited']}")
        
        if self.stats['errors']:
            print(f"\n⚠️  Errors ({len(self.stats['errors'])}):")
            for error in self.stats['errors'][:10]:
                print(f"   - {error['txn_id']}: {error['error']}")
        
        print(f"{'='*80}\n")


def main():
    parser = argparse.ArgumentParser(
        description='Sync PayTouch2 payout status from callback logs',
        formatter_class=argparse.RawDescriptionHelpFormatter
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
        help='Dry run mode - check status but do not update database'
    )
    
    args = parser.parse_args()
    
    # Validate date format if provided
    if args.date:
        try:
            datetime.strptime(args.date, '%Y-%m-%d')
        except ValueError:
            print("❌ Error: Invalid date format. Use YYYY-MM-DD")
            sys.exit(1)
    
    # Run syncer
    syncer = PayTouch2CallbackSyncer(dry_run=args.dry_run)
    syncer.run(date_str=args.date, merchant_id=args.merchant_id)


if __name__ == '__main__':
    main()
