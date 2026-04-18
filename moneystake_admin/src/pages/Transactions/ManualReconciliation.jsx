import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Badge } from '../../components/ui/badge';
import { Checkbox } from '../../components/ui/checkbox';
import { toast } from 'sonner';
import adminAPI from '../../api/admin_api';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '../../components/ui/table';
import { Search, AlertTriangle, XCircle, Edit, RefreshCw } from 'lucide-react';

export default function ManualReconciliation() {
  const navigate = useNavigate();
  const [users, setUsers] = useState([]);
  const [selectedUser, setSelectedUser] = useState('');
  const [transactionType, setTransactionType] = useState('payin');
  const [fromDate, setFromDate] = useState('');
  const [toDate, setToDate] = useState('');
  const [fromTime, setFromTime] = useState('00:00');
  const [toTime, setToTime] = useState('23:59');
  const [transactions, setTransactions] = useState([]);
  const [selectedTxns, setSelectedTxns] = useState([]);
  const [loading, setLoading] = useState(false);
  const [processing, setProcessing] = useState(false);
  
  // Search specific transaction
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [searching, setSearching] = useState(false);
  
  // Update status modal
  const [showUpdateModal, setShowUpdateModal] = useState(false);
  const [selectedTransaction, setSelectedTransaction] = useState(null);
  const [newStatus, setNewStatus] = useState('FAILED');
  const [failureReason, setFailureReason] = useState('');
  const [updating, setUpdating] = useState(false);
  
  // Pagination state
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(0);
  const [totalCount, setTotalCount] = useState(0);
  const [pageSize, setPageSize] = useState(100);

  useEffect(() => {
    fetchUsers();
  }, []);

  const fetchUsers = async () => {
    try {
      if (!adminAPI.isAuthenticated()) {
        toast.error('Please login to continue');
        navigate('/login', { replace: true });
        return;
      }

      const response = await adminAPI.getAllUsers();
      if (response.success) {
        setUsers(response.users || []);
      } else {
        toast.error(response.message || 'Failed to load users');
      }
    } catch (error) {
      console.error('Fetch users error:', error);
      if (error.message && (error.message.includes('token') || error.message.includes('401'))) {
        toast.error('Session expired. Please login again.');
        navigate('/login', { replace: true });
      } else {
        toast.error(error.message || 'Failed to load users');
      }
    }
  };

  const handleSearch = async (page = 1) => {
    if (!selectedUser) {
      toast.error('Please select a user');
      return;
    }

    if (!fromDate || !toDate) {
      toast.error('Please select date range');
      return;
    }

    try {
      setLoading(true);
      setTransactions([]);
      setSelectedTxns([]);
      setSearchResults([]);

      if (!adminAPI.isAuthenticated()) {
        toast.error('Session expired. Please login again.');
        navigate('/login', { replace: true });
        return;
      }

      const response = await adminAPI.getReconciliationTransactions({
        merchant_id: selectedUser,
        transaction_type: transactionType,
        from_date: fromDate,
        to_date: toDate,
        from_time: fromTime,
        to_time: toTime,
        page: page,
        limit: pageSize
      });

      if (response.success) {
        setTransactions(response.transactions || []);
        setCurrentPage(response.pagination?.current_page || 1);
        setTotalPages(response.pagination?.total_pages || 0);
        setTotalCount(response.pagination?.total_count || 0);
        
        if (response.transactions.length === 0) {
          toast.info('No transactions found for the selected criteria');
        } else {
          toast.success(`Loaded ${response.transactions.length} of ${response.pagination?.total_count || 0} transactions`);
        }
      } else {
        toast.error(response.message || 'Failed to load transactions');
      }
    } catch (error) {
      console.error('Search transactions error:', error);
      
      if (error.message && (error.message.includes('Session expired') || error.message.includes('token') || error.message.includes('401'))) {
        toast.error('Session expired. Please login again.');
        navigate('/login', { replace: true });
      } else {
        toast.error(error.message || 'Failed to load transactions');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleSearchTransaction = async () => {
    if (!searchQuery.trim()) {
      toast.error('Please enter a transaction ID, order ID, reference ID, or UTR');
      return;
    }

    try {
      setSearching(true);
      setSearchResults([]);
      setTransactions([]);

      if (!adminAPI.isAuthenticated()) {
        toast.error('Session expired. Please login again.');
        navigate('/login', { replace: true });
        return;
      }

      const response = await adminAPI.searchTransaction(searchQuery.trim(), transactionType);

      if (response.success) {
        setSearchResults(response.transactions || []);
        
        if (response.transactions.length === 0) {
          toast.info('No transactions found with the given ID');
        } else {
          toast.success(`Found ${response.transactions.length} transaction(s)`);
        }
      } else {
        toast.error(response.message || 'Failed to search transaction');
      }
    } catch (error) {
      console.error('Search transaction error:', error);
      
      if (error.message && (error.message.includes('Session expired') || error.message.includes('token') || error.message.includes('401'))) {
        toast.error('Session expired. Please login again.');
        navigate('/login', { replace: true });
      } else {
        toast.error(error.message || 'Failed to search transaction');
      }
    } finally {
      setSearching(false);
    }
  };

  const handleOpenUpdateModal = (txn) => {
    setSelectedTransaction(txn);
    setNewStatus('FAILED');
    setFailureReason('');
    setShowUpdateModal(true);
  };

  const handleUpdateStatus = async () => {
    if (!selectedTransaction) return;

    if (newStatus === 'FAILED' && !failureReason.trim()) {
      toast.error('Please provide a reason for marking as FAILED');
      return;
    }

    if (!window.confirm(`Are you sure you want to update status from ${selectedTransaction.status} to ${newStatus}?`)) {
      return;
    }

    try {
      setUpdating(true);

      if (!adminAPI.isAuthenticated()) {
        toast.error('Session expired. Please login again.');
        navigate('/login', { replace: true });
        return;
      }

      const response = await adminAPI.updateTransactionStatus({
        txn_id: selectedTransaction.txn_id,
        transaction_type: transactionType,
        new_status: newStatus,
        reason: failureReason.trim()
      });

      if (response.success) {
        toast.success(response.message || 'Transaction status updated successfully');
        setShowUpdateModal(false);
        
        // Refresh the search results or list
        if (searchResults.length > 0) {
          handleSearchTransaction();
        } else if (transactions.length > 0) {
          handleSearch(currentPage);
        }
      } else {
        toast.error(response.message || 'Failed to update transaction status');
      }
    } catch (error) {
      console.error('Update status error:', error);
      
      if (error.message && (error.message.includes('Session expired') || error.message.includes('token') || error.message.includes('401'))) {
        toast.error('Session expired. Please login again.');
        navigate('/login', { replace: true });
      } else {
        toast.error(error.message || 'Failed to update transaction status');
      }
    } finally {
      setUpdating(false);
    }
  };

  const handlePageChange = (newPage) => {
    if (newPage >= 1 && newPage <= totalPages) {
      setCurrentPage(newPage);
      handleSearch(newPage);
    }
  };
  
  const handlePageSizeChange = (newSize) => {
    setPageSize(newSize);
    setCurrentPage(1);
  };

  const handleSelectAll = (checked) => {
    const currentList = searchResults.length > 0 ? searchResults : transactions;
    if (checked) {
      setSelectedTxns(currentList.map(t => t.txn_id));
    } else {
      setSelectedTxns([]);
    }
  };

  const handleSelectTxn = (txnId, checked) => {
    if (checked) {
      setSelectedTxns([...selectedTxns, txnId]);
    } else {
      setSelectedTxns(selectedTxns.filter(id => id !== txnId));
    }
  };

  const handleBulkProcessFailed = async () => {
    if (selectedTxns.length === 0) {
      toast.error('Please select at least one transaction');
      return;
    }

    if (!window.confirm(`Are you sure you want to mark ${selectedTxns.length} transaction(s) as FAILED and send callbacks?`)) {
      return;
    }

    try {
      setProcessing(true);

      if (!adminAPI.isAuthenticated()) {
        toast.error('Session expired. Please login again.');
        navigate('/login', { replace: true });
        return;
      }

      const response = await adminAPI.bulkProcessFailedTransactions({
        txn_ids: selectedTxns,
        transaction_type: transactionType
      });

      if (response.success) {
        toast.success(`Successfully processed ${response.processed_count} transaction(s)`);
        
        // Refresh the list
        if (searchResults.length > 0) {
          handleSearchTransaction();
        } else {
          handleSearch(currentPage);
        }
        setSelectedTxns([]);
      } else {
        toast.error(response.message || 'Failed to process transactions');
      }
    } catch (error) {
      console.error('Bulk process error:', error);
      
      if (error.message && (error.message.includes('Session expired') || error.message.includes('token') || error.message.includes('401'))) {
        toast.error('Session expired. Please login again.');
        navigate('/login', { replace: true });
      } else {
        toast.error(error.message || 'Failed to process transactions');
      }
    } finally {
      setProcessing(false);
    }
  };

  const getStatusBadge = (status) => {
    const statusConfig = {
      SUCCESS: { color: 'bg-green-500', text: 'Success' },
      PENDING: { color: 'bg-yellow-500', text: 'Pending' },
      INITIATED: { color: 'bg-blue-500', text: 'Initiated' },
      QUEUED: { color: 'bg-orange-500', text: 'Queued' },
      FAILED: { color: 'bg-red-500', text: 'Failed' },
      CANCELLED: { color: 'bg-gray-500', text: 'Cancelled' }
    };

    const config = statusConfig[status] || { color: 'bg-gray-500', text: status };
    
    return (
      <Badge className={config.color}>
        {config.text}
      </Badge>
    );
  };

  const formatAmount = (amount) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR'
    }).format(amount);
  };

  const formatDate = (dateString) => {
    if (!dateString) return '-';
    return new Date(dateString).toLocaleString('en-IN', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const currentList = searchResults.length > 0 ? searchResults : transactions;

  return (
    <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-purple-600 via-indigo-600 to-blue-600 bg-clip-text text-transparent mb-1">
            Manual Reconciliation
          </h1>
          <p className="text-gray-600 text-sm font-medium">
            Search and update transaction status with callback support
          </p>
        </div>
      </div>

      {/* Quick Search Card */}
      <Card className="border-2 border-blue-200 shadow-lg">
        <CardHeader className="bg-gradient-to-r from-blue-50 to-cyan-50 border-b-2 border-blue-200 py-3">
          <CardTitle className="text-lg font-bold text-gray-800 flex items-center gap-2">
            <Search className="h-5 w-5 text-blue-600" />
            Quick Transaction Search
          </CardTitle>
        </CardHeader>
        <CardContent className="pt-4">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div>
              <label className="text-sm font-medium text-gray-700 mb-1 block">Transaction Type</label>
              <select
                className="w-full border-2 rounded-md p-2 text-sm font-medium h-10 focus:border-blue-500 focus:ring-2 focus:ring-blue-200"
                value={transactionType}
                onChange={(e) => setTransactionType(e.target.value)}
              >
                <option value="payin">Payin</option>
                <option value="payout">Payout</option>
              </select>
            </div>

            <div className="md:col-span-2">
              <label className="text-sm font-medium text-gray-700 mb-1 block">
                Transaction ID / Order ID / Reference ID / UTR
              </label>
              <Input
                type="text"
                placeholder="Enter txn_id, order_id, reference_id, or UTR"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSearchTransaction()}
                className="w-full border-2 text-sm h-10"
              />
              <p className="text-xs text-gray-500 mt-1">
                Search by any identifier: Transaction ID, Order ID, Reference ID, or Bank UTR
              </p>
            </div>

            <div className="flex items-end">
              <Button
                onClick={handleSearchTransaction}
                disabled={searching}
                className="w-full bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-700 hover:to-cyan-700 text-white font-semibold text-sm h-10"
              >
                <Search className="w-4 h-4 mr-2" />
                {searching ? 'Searching...' : 'Search'}
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Bulk Search Filters */}
      <Card className="border-2 border-purple-200 shadow-lg">
        <CardHeader className="bg-gradient-to-r from-purple-50 to-indigo-50 border-b-2 border-purple-200 py-3">
          <CardTitle className="text-lg font-bold text-gray-800 flex items-center gap-2">
            <Search className="h-5 w-5 text-purple-600" />
            Bulk Search by Date Range
          </CardTitle>
        </CardHeader>
        <CardContent className="pt-4">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div>
              <label className="text-sm font-medium text-gray-700 mb-1 block">User / Merchant</label>
              <select
                className="w-full border-2 rounded-md p-2 text-sm font-medium h-10 focus:border-purple-500 focus:ring-2 focus:ring-purple-200"
                value={selectedUser}
                onChange={(e) => setSelectedUser(e.target.value)}
              >
                <option value="">Select User</option>
                {users.map((user) => (
                  <option key={user.merchant_id} value={user.merchant_id}>
                    {user.full_name} ({user.merchant_id})
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="text-sm font-medium text-gray-700 mb-1 block">From Date</label>
              <Input
                type="date"
                value={fromDate}
                onChange={(e) => setFromDate(e.target.value)}
                className="w-full border-2 text-sm h-10"
              />
            </div>

            <div>
              <label className="text-sm font-medium text-gray-700 mb-1 block">To Date</label>
              <Input
                type="date"
                value={toDate}
                onChange={(e) => setToDate(e.target.value)}
                className="w-full border-2 text-sm h-10"
              />
            </div>

            <div>
              <label className="text-sm font-medium text-gray-700 mb-1 block">From Time</label>
              <Input
                type="time"
                value={fromTime}
                onChange={(e) => setFromTime(e.target.value)}
                className="w-full border-2 text-sm h-10"
              />
            </div>

            <div>
              <label className="text-sm font-medium text-gray-700 mb-1 block">To Time</label>
              <Input
                type="time"
                value={toTime}
                onChange={(e) => setToTime(e.target.value)}
                className="w-full border-2 text-sm h-10"
              />
            </div>

            <div>
              <label className="text-sm font-medium text-gray-700 mb-1 block">Records per page</label>
              <select
                className="w-full border-2 rounded-md p-2 text-sm font-medium h-10 focus:border-purple-500 focus:ring-2 focus:ring-purple-200"
                value={pageSize}
                onChange={(e) => handlePageSizeChange(Number(e.target.value))}
              >
                <option value={100}>100</option>
                <option value={500}>500</option>
                <option value={1000}>1,000</option>
                <option value={5000}>5,000</option>
                <option value={10000}>10,000</option>
                <option value={50000}>50,000</option>
              </select>
            </div>

            <div className="flex items-end">
              <Button
                onClick={() => handleSearch(1)}
                disabled={loading}
                className="w-full bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 text-white font-semibold text-sm h-10"
              >
                <Search className="w-4 h-4 mr-2" />
                {loading ? 'Searching...' : 'Search'}
              </Button>
            </div>

            <div className="flex items-end">
              <Button
                onClick={handleBulkProcessFailed}
                disabled={processing || selectedTxns.length === 0}
                className="w-full bg-gradient-to-r from-red-600 to-pink-600 hover:from-red-700 hover:to-pink-700 text-white font-semibold text-sm h-10"
              >
                <XCircle className="w-4 h-4 mr-2" />
                {processing ? 'Processing...' : `Mark Failed (${selectedTxns.length})`}
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Transactions Table */}
      {currentList.length > 0 && (
        <Card className="border-2 border-gray-200 shadow-lg">
          <CardHeader className="bg-gradient-to-r from-purple-50 to-indigo-50 border-b-2 border-gray-200 py-3">
            <div className="flex justify-between items-center">
              <CardTitle className="text-lg font-bold text-gray-800">
                {searchResults.length > 0 ? 'Search Results' : `${transactionType === 'payin' ? 'Initiated Payins' : 'Queued/Initiated Payouts'}`}
                {transactions.length > 0 && searchResults.length === 0 && (
                  <span className="text-sm font-normal text-gray-600 ml-2">
                    (Page {currentPage} of {totalPages} - Showing {transactions.length} of {totalCount.toLocaleString()})
                  </span>
                )}
              </CardTitle>
              <div className="flex items-center gap-2">
                <Checkbox
                  checked={selectedTxns.length === currentList.length && currentList.length > 0}
                  onCheckedChange={handleSelectAll}
                />
                <span className="text-sm font-medium text-gray-700">Select All</span>
              </div>
            </div>
          </CardHeader>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead className="w-12">Select</TableHead>
                    <TableHead>Transaction ID</TableHead>
                    <TableHead>Order ID</TableHead>
                    {transactionType === 'payin' ? (
                      <>
                        <TableHead>Bank Ref (UTR)</TableHead>
                        <TableHead>Customer</TableHead>
                        <TableHead>Payment Mode</TableHead>
                      </>
                    ) : (
                      <>
                        <TableHead>Reference ID</TableHead>
                        <TableHead>UTR</TableHead>
                        <TableHead>Beneficiary</TableHead>
                        <TableHead>Account No</TableHead>
                      </>
                    )}
                    <TableHead>Amount</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead>Error Message</TableHead>
                    <TableHead>Callback URL</TableHead>
                    <TableHead>Created At</TableHead>
                    <TableHead>Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {currentList.map((txn) => (
                    <TableRow key={txn.txn_id}>
                      <TableCell>
                        <Checkbox
                          checked={selectedTxns.includes(txn.txn_id)}
                          onCheckedChange={(checked) => handleSelectTxn(txn.txn_id, checked)}
                        />
                      </TableCell>
                      <TableCell className="font-mono text-sm">{txn.txn_id}</TableCell>
                      <TableCell className="font-mono text-sm">{txn.order_id || '-'}</TableCell>
                      {transactionType === 'payin' ? (
                        <>
                          <TableCell className="font-mono text-xs">{txn.bank_ref_no || '-'}</TableCell>
                          <TableCell>
                            <div>
                              <div className="text-sm">{txn.payee_name || '-'}</div>
                              <div className="text-xs text-gray-500">{txn.payee_mobile || '-'}</div>
                            </div>
                          </TableCell>
                          <TableCell>{txn.payment_mode || '-'}</TableCell>
                        </>
                      ) : (
                        <>
                          <TableCell className="font-mono text-xs">{txn.reference_id || '-'}</TableCell>
                          <TableCell className="font-mono text-xs">{txn.utr || '-'}</TableCell>
                          <TableCell>
                            <div>
                              <div className="text-sm">{txn.bene_name || '-'}</div>
                              <div className="text-xs text-gray-500">{txn.bene_mobile || '-'}</div>
                            </div>
                          </TableCell>
                          <TableCell className="font-mono text-sm">{txn.account_no || txn.vpa || '-'}</TableCell>
                        </>
                      )}
                      <TableCell className="font-semibold">{formatAmount(txn.amount)}</TableCell>
                      <TableCell>{getStatusBadge(txn.status)}</TableCell>
                      <TableCell>
                        <div className="max-w-xs truncate text-xs" title={txn.error_message}>
                          {txn.error_message || '-'}
                        </div>
                      </TableCell>
                      <TableCell>
                        <div className="max-w-xs truncate text-xs" title={txn.callback_url}>
                          {txn.callback_url || '-'}
                        </div>
                      </TableCell>
                      <TableCell className="text-sm">{formatDate(txn.created_at)}</TableCell>
                      <TableCell>
                        <Button
                          onClick={() => handleOpenUpdateModal(txn)}
                          size="sm"
                          className="bg-blue-600 hover:bg-blue-700 text-white"
                        >
                          <Edit className="w-3 h-3 mr-1" />
                          Update
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </CardContent>
          
          {/* Pagination Controls */}
          {totalPages > 1 && searchResults.length === 0 && (
            <div className="border-t-2 border-gray-200 p-4 bg-gray-50">
              <div className="flex justify-between items-center">
                <div className="text-sm text-gray-600 font-medium">
                  Showing {((currentPage - 1) * pageSize) + 1} to {Math.min(currentPage * pageSize, totalCount)} of {totalCount.toLocaleString()} transactions
                </div>
                
                <div className="flex items-center gap-2">
                  <Button
                    onClick={() => handlePageChange(1)}
                    disabled={currentPage === 1}
                    className="px-3 py-1 text-sm h-9 bg-white border-2 border-gray-300 text-gray-700 hover:bg-gray-100 disabled:opacity-50"
                  >
                    First
                  </Button>
                  
                  <Button
                    onClick={() => handlePageChange(currentPage - 1)}
                    disabled={currentPage === 1}
                    className="px-3 py-1 text-sm h-9 bg-white border-2 border-gray-300 text-gray-700 hover:bg-gray-100 disabled:opacity-50"
                  >
                    Previous
                  </Button>
                  
                  <div className="flex items-center gap-2 px-3">
                    <span className="text-sm font-medium text-gray-700">Page</span>
                    <Input
                      type="number"
                      min="1"
                      max={totalPages}
                      value={currentPage}
                      onChange={(e) => {
                        const page = parseInt(e.target.value);
                        if (page >= 1 && page <= totalPages) {
                          handlePageChange(page);
                        }
                      }}
                      className="w-20 text-center border-2 text-sm h-9"
                    />
                    <span className="text-sm font-medium text-gray-700">of {totalPages}</span>
                  </div>
                  
                  <Button
                    onClick={() => handlePageChange(currentPage + 1)}
                    disabled={currentPage === totalPages}
                    className="px-3 py-1 text-sm h-9 bg-white border-2 border-gray-300 text-gray-700 hover:bg-gray-100 disabled:opacity-50"
                  >
                    Next
                  </Button>
                  
                  <Button
                    onClick={() => handlePageChange(totalPages)}
                    disabled={currentPage === totalPages}
                    className="px-3 py-1 text-sm h-9 bg-white border-2 border-gray-300 text-gray-700 hover:bg-gray-100 disabled:opacity-50"
                  >
                    Last
                  </Button>
                </div>
              </div>
            </div>
          )}
        </Card>
      )}

      {/* Update Status Modal */}
      {showUpdateModal && selectedTransaction && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <Card className="w-full max-w-2xl mx-4">
            <CardHeader className="bg-gradient-to-r from-blue-50 to-cyan-50 border-b-2 border-blue-200">
              <CardTitle className="text-lg font-bold text-gray-800 flex items-center gap-2">
                <Edit className="h-5 w-5 text-blue-600" />
                Update Transaction Status
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-4">
              <div className="space-y-4">
                <div className="bg-gray-50 p-4 rounded-lg border-2 border-gray-200">
                  <div className="grid grid-cols-2 gap-3 text-sm">
                    <div>
                      <span className="font-semibold text-gray-700">Transaction ID:</span>
                      <p className="font-mono text-gray-900">{selectedTransaction.txn_id}</p>
                    </div>
                    <div>
                      <span className="font-semibold text-gray-700">Order ID:</span>
                      <p className="font-mono text-gray-900">{selectedTransaction.order_id || '-'}</p>
                    </div>
                    <div>
                      <span className="font-semibold text-gray-700">Current Status:</span>
                      <p className="mt-1">{getStatusBadge(selectedTransaction.status)}</p>
                    </div>
                    <div>
                      <span className="font-semibold text-gray-700">Amount:</span>
                      <p className="text-gray-900 font-semibold">{formatAmount(selectedTransaction.amount)}</p>
                    </div>
                  </div>
                </div>

                <div>
                  <label className="text-sm font-medium text-gray-700 mb-2 block">New Status</label>
                  <select
                    className="w-full border-2 rounded-md p-2 text-sm font-medium h-10 focus:border-blue-500 focus:ring-2 focus:ring-blue-200"
                    value={newStatus}
                    onChange={(e) => setNewStatus(e.target.value)}
                  >
                    <option value="FAILED">FAILED</option>
                    <option value="SUCCESS">SUCCESS</option>
                    <option value="PENDING">PENDING</option>
                  </select>
                </div>

                <div>
                  <label className="text-sm font-medium text-gray-700 mb-2 block">
                    Reason / Message {newStatus === 'FAILED' && <span className="text-red-500">*</span>}
                  </label>
                  <textarea
                    className="w-full border-2 rounded-md p-2 text-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-200"
                    rows="4"
                    placeholder="Enter reason for status change..."
                    value={failureReason}
                    onChange={(e) => setFailureReason(e.target.value)}
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    This message will be sent in the callback to the merchant
                  </p>
                </div>

                {selectedTransaction.callback_url && (
                  <div className="bg-blue-50 p-3 rounded-lg border border-blue-200">
                    <p className="text-xs font-semibold text-blue-800 mb-1">Callback URL:</p>
                    <p className="text-xs text-blue-700 break-all">{selectedTransaction.callback_url}</p>
                  </div>
                )}

                <div className="flex gap-3 pt-4">
                  <Button
                    onClick={handleUpdateStatus}
                    disabled={updating}
                    className="flex-1 bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-700 hover:to-cyan-700 text-white font-semibold"
                  >
                    <RefreshCw className="w-4 h-4 mr-2" />
                    {updating ? 'Updating...' : 'Update Status & Send Callback'}
                  </Button>
                  <Button
                    onClick={() => setShowUpdateModal(false)}
                    disabled={updating}
                    className="px-6 bg-gray-500 hover:bg-gray-600 text-white font-semibold"
                  >
                    Cancel
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Info Card */}
      <Card className="border-2 border-blue-200 bg-blue-50">
        <CardContent className="pt-4">
          <div className="flex items-start gap-3">
            <AlertTriangle className="h-5 w-5 text-blue-600 mt-0.5" />
            <div className="text-sm text-blue-800">
              <p className="font-semibold mb-2">Important Information:</p>
              <ul className="list-disc list-inside space-y-1">
                <li>Quick Search: Search any transaction by txn_id, order_id, reference_id, or UTR regardless of status</li>
                <li>Bulk Search: For date range based search (shows only INITIATED/QUEUED transactions)</li>
                <li>Update Status: Click "Update" button to change transaction status and send callback</li>
                <li>Mark as FAILED: Select transactions and use "Mark Failed" for bulk processing</li>
                <li>Search Fields: Transaction ID, Order ID, Reference ID (payout), Bank UTR (payin/payout)</li>
                <li>Callbacks will be sent to the URLs stored in the transaction payload</li>
                <li>All status changes are logged and cannot be undone. Please verify before processing.</li>
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
