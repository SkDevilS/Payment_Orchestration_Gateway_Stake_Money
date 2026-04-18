#!/usr/bin/env python3
"""
Script to mark transactions as FAILED for a particular merchant where status is NULL
Handles both payin_transactions and payout_transactions tables
Sends callbacks to merchant for suspicious transactions
"""

import pymysql
import requests
import json
from datetime import datetime
from config import Config

def get_db_connection():
    """Create and return database connection"""
    return pymysql.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

def send_merchant_callback(txn_data, transaction_type, callback_url):
    """
    Send callback to merchant for suspicious transaction
    
    Args:
        txn_data: Transaction data dictionary
        transaction_type: 'payin' or 'payout'
        callback_url: Merchant's callback URL
        
    Returns:
        dict: Result of callback attempt
    """
    if not callback_url or not callback_url.strip():
        return {'success': False, 'message': 'No callback URL'}
    
    # Prepare callback payload based on transaction type
    if transaction_type == 'payin':
        callback_payload = {
            'txn_id': txn_data['txn_id'],
            'order_id': txn_data.get('order_id', ''),
            'amount': float(txn_data['amount']),
            'status': 'FAILED',
            'error_message': 'Transaction marked as failed due to NULL status - Suspicious transaction',
            'pg_partner': txn_data.get('pg_partner', ''),
            'pg_txn_id': txn_data.get('pg_txn_id', ''),
            'bank_ref_no': txn_data.get('bank_ref_no', ''),
            'timestamp': datetime.now().isoformat(),
            'reason': 'SUSPICIOUS_NULL_STATUS'
        }
    else:  # payout
        callback_payload = {
            'txn_id': txn_data['txn_id'],
            'reference_id': txn_data.get('reference_id', ''),
            'order_id': txn_data.get('order_id', ''),
            'amount': float(txn_data['amount']),
            'status': 'FAILED',
            'error_message': 'Transaction marked as failed due to NULL status - Suspicious transaction',
            'pg_partner': txn_data.get('pg_partner', ''),
            'pg_txn_id': txn_data.get('pg_txn_id', ''),
            'utr': txn_data.get('utr', ''),
            'timestamp': datetime.now().isoformat(),
            'reason': 'SUSPICIOUS_NULL_STATUS'
        }
    
    print(f"  📤 Sending callback to: {callback_url}")
    print(f"  📦 Payload: {json.dumps(callback_payload, indent=4)}")
    
    try:
        response = requests.post(
            callback_url,
            json=callback_payload,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        print(f"  ✅ Callback response: {response.status_code}")
        
        return {
            'success': True,
            'status_code': response.status_code,
            'response': response.text[:500]
        }
        
    except requests.exceptions.Timeout:
        print(f"  ⚠️  Callback timeout")
        return {'success': False, 'message': 'Timeout'}
        
    except requests.exceptions.RequestException as e:
        print(f"  ❌ Callback failed: {str(e)}")
        return {'success': False, 'message': str(e)}
        
    except Exception as e:
        print(f"  ❌ Unexpected error: {str(e)}")
        return {'success': False, 'message': str(e)}

def log_callback_attempt(conn, merchant_id, txn_id, callback_url, request_data, response_code, response_data):
    """Log callback attempt to database"""
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO callback_logs 
                (merchant_id, txn_id, callback_url, request_data, response_code, response_data, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, NOW())
            """, (
                merchant_id,
                txn_id,
                callback_url,
                json.dumps(request_data),
                response_code,
                response_data[:1000] if response_data else ''
            ))
            conn.commit()
    except Exception as e:
        print(f"  ⚠️  Failed to log callback: {e}")

def check_null_status_transactions(merchant_id, transaction_type='both'):
    """
    Check for transactions with NULL status for a merchant
    
    Args:
        merchant_id: The merchant ID to check
        transaction_type: 'payin', 'payout', or 'both'
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            results = {}
            
            if transaction_type in ['payin', 'both']:
                # Check payin transactions with callback_url
                cursor.execute("""
                    SELECT 
                        txn_id, order_id, amount, pg_partner, 
                        pg_txn_id, bank_ref_no, callback_url,
                        created_at, updated_at
                    FROM payin_transactions
                    WHERE merchant_id = %s 
                    AND (status IS NULL OR status = '')
                    ORDER BY created_at DESC
                """, (merchant_id,))
                results['payin'] = cursor.fetchall()
            
            if transaction_type in ['payout', 'both']:
                # Check payout transactions with callback_url
                cursor.execute("""
                    SELECT 
                        txn_id, reference_id, order_id, amount, pg_partner,
                        pg_txn_id, utr, callback_url,
                        created_at, updated_at
                    FROM payout_transactions
                    WHERE merchant_id = %s 
                    AND (status IS NULL OR status = '')
                    ORDER BY created_at DESC
                """, (merchant_id,))
                results['payout'] = cursor.fetchall()
            
            return results
    finally:
        conn.close()

def mark_transactions_as_failed(merchant_id, transaction_type='both', dry_run=True, send_callbacks=True):
    """
    Mark transactions with NULL status as FAILED and send callbacks
    
    Args:
        merchant_id: The merchant ID
        transaction_type: 'payin', 'payout', or 'both'
        dry_run: If True, only show what would be updated without making changes
        send_callbacks: If True, send callbacks to merchant
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            results = {
                'payin_updated': 0,
                'payout_updated': 0,
                'payin_transactions': [],
                'payout_transactions': [],
                'callbacks_sent': 0,
                'callbacks_failed': 0
            }
            
            if transaction_type in ['payin', 'both']:
                # Get payin transactions first
                cursor.execute("""
                    SELECT txn_id, order_id, amount, pg_partner, pg_txn_id, 
                           bank_ref_no, callback_url, created_at
                    FROM payin_transactions
                    WHERE merchant_id = %s 
                    AND (status IS NULL OR status = '')
                """, (merchant_id,))
                payin_txns = cursor.fetchall()
                results['payin_transactions'] = payin_txns
                
                if not dry_run and payin_txns:
                    # Update payin transactions
                    cursor.execute("""
                        UPDATE payin_transactions
                        SET 
                            status = 'FAILED',
                            error_message = 'Transaction marked as failed due to NULL status - Suspicious transaction',
                            updated_at = NOW(),
                            completed_at = NOW()
                        WHERE merchant_id = %s 
                        AND (status IS NULL OR status = '')
                    """, (merchant_id,))
                    results['payin_updated'] = cursor.rowcount
                    conn.commit()
                    
                    # Send callbacks for each transaction
                    if send_callbacks:
                        for txn in payin_txns:
                            if txn.get('callback_url'):
                                print(f"\n📞 Sending callback for payin txn: {txn['txn_id']}")
                                callback_result = send_merchant_callback(txn, 'payin', txn['callback_url'])
                                
                                # Log callback attempt
                                log_callback_attempt(
                                    conn,
                                    merchant_id,
                                    txn['txn_id'],
                                    txn['callback_url'],
                                    {'txn_id': txn['txn_id'], 'type': 'payin', 'status': 'FAILED'},
                                    callback_result.get('status_code', 0),
                                    callback_result.get('response', callback_result.get('message', ''))
                                )
                                
                                if callback_result['success']:
                                    results['callbacks_sent'] += 1
                                else:
                                    results['callbacks_failed'] += 1
                            else:
                                print(f"  ⚠️  No callback URL for txn: {txn['txn_id']}")
            
            if transaction_type in ['payout', 'both']:
                # Get payout transactions first
                cursor.execute("""
                    SELECT txn_id, reference_id, order_id, amount, pg_partner,
                           pg_txn_id, utr, callback_url, created_at
                    FROM payout_transactions
                    WHERE merchant_id = %s 
                    AND (status IS NULL OR status = '')
                """, (merchant_id,))
                payout_txns = cursor.fetchall()
                results['payout_transactions'] = payout_txns
                
                if not dry_run and payout_txns:
                    # Update payout transactions
                    cursor.execute("""
                        UPDATE payout_transactions
                        SET 
                            status = 'FAILED',
                            error_message = 'Transaction marked as failed due to NULL status - Suspicious transaction',
                            updated_at = NOW(),
                            completed_at = NOW()
                        WHERE merchant_id = %s 
                        AND (status IS NULL OR status = '')
                    """, (merchant_id,))
                    results['payout_updated'] = cursor.rowcount
                    conn.commit()
                    
                    # Send callbacks for each transaction
                    if send_callbacks:
                        for txn in payout_txns:
                            if txn.get('callback_url'):
                                print(f"\n📞 Sending callback for payout txn: {txn['txn_id']}")
                                callback_result = send_merchant_callback(txn, 'payout', txn['callback_url'])
                                
                                # Log callback attempt
                                log_callback_attempt(
                                    conn,
                                    merchant_id,
                                    txn['txn_id'],
                                    txn['callback_url'],
                                    {'txn_id': txn['txn_id'], 'type': 'payout', 'status': 'FAILED'},
                                    callback_result.get('status_code', 0),
                                    callback_result.get('response', callback_result.get('message', ''))
                                )
                                
                                if callback_result['success']:
                                    results['callbacks_sent'] += 1
                                else:
                                    results['callbacks_failed'] += 1
                            else:
                                print(f"  ⚠️  No callback URL for txn: {txn['txn_id']}")
            
            if not dry_run:
                print("\n✓ Changes committed to database")
            
            return results
    except Exception as e:
        conn.rollback()
        print(f"✗ Error occurred: {e}")
        raise
    finally:
        conn.close()

def print_results(results, dry_run=True):
    """Print formatted results"""
    mode = "DRY RUN" if dry_run else "ACTUAL UPDATE"
    print(f"\n{'='*70}")
    print(f"  {mode} RESULTS")
    print(f"{'='*70}\n")
    
    # Payin transactions
    if 'payin_transactions' in results and results['payin_transactions']:
        print(f"PAYIN TRANSACTIONS ({len(results['payin_transactions'])} found):")
        print("-" * 70)
        for txn in results['payin_transactions']:
            print(f"  TXN ID: {txn['txn_id']}")
            print(f"  Order ID: {txn.get('order_id', 'N/A')}")
            print(f"  Amount: ₹{txn['amount']}")
            print(f"  PG Partner: {txn.get('pg_partner', 'N/A')}")
            print(f"  Callback URL: {txn.get('callback_url', 'Not set')[:50]}...")
            print(f"  Created: {txn['created_at']}")
            print()
        
        if not dry_run:
            print(f"✓ Updated {results['payin_updated']} payin transaction(s)\n")
    else:
        print("PAYIN TRANSACTIONS: None found with NULL status\n")
    
    # Payout transactions
    if 'payout_transactions' in results and results['payout_transactions']:
        print(f"PAYOUT TRANSACTIONS ({len(results['payout_transactions'])} found):")
        print("-" * 70)
        for txn in results['payout_transactions']:
            print(f"  TXN ID: {txn['txn_id']}")
            print(f"  Reference ID: {txn.get('reference_id', 'N/A')}")
            print(f"  Order ID: {txn.get('order_id', 'N/A')}")
            print(f"  Amount: ₹{txn['amount']}")
            print(f"  PG Partner: {txn.get('pg_partner', 'N/A')}")
            print(f"  Callback URL: {txn.get('callback_url', 'Not set')[:50]}...")
            print(f"  Created: {txn['created_at']}")
            print()
        
        if not dry_run:
            print(f"✓ Updated {results['payout_updated']} payout transaction(s)\n")
    else:
        print("PAYOUT TRANSACTIONS: None found with NULL status\n")
    
    # Callback summary
    if not dry_run and ('callbacks_sent' in results or 'callbacks_failed' in results):
        print("CALLBACK SUMMARY:")
        print("-" * 70)
        print(f"  ✅ Callbacks sent successfully: {results.get('callbacks_sent', 0)}")
        print(f"  ❌ Callbacks failed: {results.get('callbacks_failed', 0)}")
        print()
    
    print(f"{'='*70}\n")

def main():
    """Main execution function"""
    print("\n" + "="*70)
    print("  MARK FAILED TRANSACTIONS (NULL STATUS)")
    print("  WITH SUSPICIOUS TRANSACTION CALLBACKS")
    print("="*70 + "\n")
    
    # Get merchant ID
    merchant_id = input("Enter Merchant ID: ").strip()
    if not merchant_id:
        print("✗ Merchant ID is required")
        return
    
    # Get transaction type
    print("\nTransaction Type:")
    print("  1. Payin only")
    print("  2. Payout only")
    print("  3. Both (default)")
    choice = input("Enter choice (1-3): ").strip()
    
    transaction_type = 'both'
    if choice == '1':
        transaction_type = 'payin'
    elif choice == '2':
        transaction_type = 'payout'
    
    # Ask about callbacks
    send_callbacks_input = input("\nSend callbacks to merchant? (yes/no, default: yes): ").strip().lower()
    send_callbacks = send_callbacks_input != 'no'
    
    # First, do a dry run
    print(f"\nSearching for transactions with NULL status for merchant: {merchant_id}")
    print(f"Transaction type: {transaction_type.upper()}")
    print(f"Send callbacks: {'YES' if send_callbacks else 'NO'}\n")
    
    try:
        results = mark_transactions_as_failed(merchant_id, transaction_type, dry_run=True, send_callbacks=False)
        print_results(results, dry_run=True)
        
        # Check if any transactions found
        total_found = len(results.get('payin_transactions', [])) + len(results.get('payout_transactions', []))
        
        if total_found == 0:
            print("No transactions with NULL status found for this merchant.")
            return
        
        # Count transactions with callback URLs
        txns_with_callbacks = sum(1 for txn in results.get('payin_transactions', []) if txn.get('callback_url'))
        txns_with_callbacks += sum(1 for txn in results.get('payout_transactions', []) if txn.get('callback_url'))
        
        print(f"Transactions with callback URLs: {txns_with_callbacks}/{total_found}")
        
        # Ask for confirmation
        confirm = input(f"\nDo you want to mark these {total_found} transaction(s) as FAILED? (yes/no): ").strip().lower()
        
        if confirm == 'yes':
            print("\nExecuting update...")
            results = mark_transactions_as_failed(merchant_id, transaction_type, dry_run=False, send_callbacks=send_callbacks)
            print_results(results, dry_run=False)
            print("✓ Operation completed successfully!")
        else:
            print("\n✗ Operation cancelled by user")
    
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
