import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Wallet, Download, Search, User, RefreshCw } from 'lucide-react'
import { toast } from 'sonner'
import adminAPI from '@/api/admin_api'
import { formatCurrency } from '@/lib/utils'

export default function WalletStatement() {
  const [fromDate, setFromDate] = useState('')
  const [toDate, setToDate] = useState('')
  const [transactions, setTransactions] = useState([])
  const [showFilters, setShowFilters] = useState(false)
  const [entriesPerPage, setEntriesPerPage] = useState(10)
  const [searchTerm, setSearchTerm] = useState('')
  const [currentPage, setCurrentPage] = useState(1)
  const [loading, setLoading] = useState(false)
  const [loadingUsers, setLoadingUsers] = useState(true)
  const [users, setUsers] = useState([])
  const [filteredUsers, setFilteredUsers] = useState([])
  const [userSearchTerm, setUserSearchTerm] = useState('')
  const [selectedUser, setSelectedUser] = useState(null)
  const [showDropdown, setShowDropdown] = useState(false)
  const [walletBalance, setWalletBalance] = useState(0)
  const [txnTypeFilter, setTxnTypeFilter] = useState('') // New filter for transaction type

  // Format date exactly like PayinReport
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

  useEffect(() => {
    loadUsers()
  }, [])

  useEffect(() => {
    if (userSearchTerm) {
      const filtered = users.filter(user => 
        user.full_name.toLowerCase().includes(userSearchTerm.toLowerCase()) ||
        user.merchant_id.toLowerCase().includes(userSearchTerm.toLowerCase()) ||
        user.email.toLowerCase().includes(userSearchTerm.toLowerCase())
      )
      setFilteredUsers(filtered)
    } else {
      setFilteredUsers(users)
    }
  }, [userSearchTerm, users])

  const loadUsers = async () => {
    try {
      setLoadingUsers(true)
      const response = await adminAPI.getUsers()
      if (response.success) {
        const userList = response.users || []
        setUsers(Array.isArray(userList) ? userList : [])
        setFilteredUsers(Array.isArray(userList) ? userList : [])
      } else {
        setUsers([])
        setFilteredUsers([])
      }
    } catch (error) {
      toast.error('Failed to load users')
      console.error('Load users error:', error)
      setUsers([])
      setFilteredUsers([])
    } finally {
      setLoadingUsers(false)
    }
  }

  const handleSelectUser = (user) => {
    setSelectedUser(user)
    setUserSearchTerm(user.full_name)
    setShowDropdown(false)
    fetchTransactions(user.merchant_id)
    fetchWalletBalance(user.merchant_id)
  }

  const fetchWalletBalance = async (merchantId) => {
    if (!merchantId) return
    
    try {
      const response = await adminAPI.getMerchantWalletOverview(merchantId)
      if (response.success && response.data) {
        setWalletBalance(response.data.balance || 0)
      }
    } catch (error) {
      console.error('Fetch wallet balance error:', error)
    }
  }

  const fetchTransactions = async (merchantId) => {
    if (!merchantId) return
    
    try {
      setLoading(true)
      const filters = { merchant_id: merchantId }
      if (fromDate) filters.from_date = fromDate
      if (toDate) filters.to_date = toDate
      if (txnTypeFilter) filters.txn_type = txnTypeFilter
      
      const response = await adminAPI.getMerchantWalletStatement(merchantId, filters)
      if (response.success) {
        setTransactions(response.transactions || [])
        // Don't set balance from statement, use wallet overview balance
      }
    } catch (error) {
      toast.error('Failed to load transactions')
      console.error('Fetch transactions error:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = () => {
    if (selectedUser) {
      fetchTransactions(selectedUser.merchant_id)
      fetchWalletBalance(selectedUser.merchant_id)
      toast.success('Search applied successfully!')
    } else {
      toast.error('Please select a merchant first')
    }
  }

  const handleReset = () => {
    setFromDate('')
    setToDate('')
    setSearchTerm('')
    setTxnTypeFilter('')
    if (selectedUser) {
      fetchTransactions(selectedUser.merchant_id)
      fetchWalletBalance(selectedUser.merchant_id)
    }
    toast.info('Filters reset')
  }

  const handleExport = () => {
    if (transactions.length === 0) {
      toast.error('No data to export')
      return
    }
    
    const headers = ['Transaction ID', 'Type', 'Status', 'Amount', 'Description', 'Admin ID', 'Date']
    const csvData = transactions.map(txn => [
      txn.txn_id,
      txn.txn_type,
      txn.status,
      txn.amount,
      txn.description,
      txn.admin_id || '-',
      formatDate(txn.created_at)
    ])
    
    const csv = [headers, ...csvData].map(row => row.join(',')).join('\n')
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `wallet_statement_${selectedUser?.merchant_id}_${new Date().toISOString().split('T')[0]}.csv`
    a.click()
    
    toast.success('Report exported successfully!')
  }

  const filteredTransactions = transactions.filter(txn => {
    if (!searchTerm) return true
    return (
      txn.txn_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      txn.description.toLowerCase().includes(searchTerm.toLowerCase())
    )
  })

  // Pagination calculations
  const totalPages = Math.ceil(filteredTransactions.length / entriesPerPage)
  const startIndex = (currentPage - 1) * entriesPerPage
  const endIndex = startIndex + entriesPerPage
  const currentTransactions = filteredTransactions.slice(startIndex, endIndex)

  const handlePageChange = (page) => {
    setCurrentPage(page)
  }

  const handlePrevious = () => {
    if (currentPage > 1) {
      setCurrentPage(currentPage - 1)
    }
  }

  const handleNext = () => {
    if (currentPage < totalPages) {
      setCurrentPage(currentPage + 1)
    }
  }

  return (
    <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-purple-600 via-indigo-600 to-blue-600 bg-clip-text text-transparent mb-1">Wallet Statement</h1>
          <p className="text-gray-600 text-sm font-medium">View merchant fund topups, fetches, settlements, and fund request approvals/rejections</p>
        </div>
        <div className="flex gap-2">
          {selectedUser && (
            <Button
              onClick={() => fetchTransactions(selectedUser.merchant_id)}
              variant="outline"
              className="border-2 font-semibold text-sm h-9"
            >
              <RefreshCw className="h-4 w-4 mr-2" />
              Refresh
            </Button>
          )}
          <Button
            onClick={handleExport}
            disabled={!selectedUser || transactions.length === 0}
            className="bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700 text-white font-semibold text-sm h-9"
          >
            <Download className="h-4 w-4 mr-2" />
            Export
          </Button>
          <Button
            onClick={() => setShowFilters(!showFilters)}
            className="bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 text-white font-semibold text-sm h-9"
          >
            <Search className="h-4 w-4 mr-2" />
            {showFilters ? 'Hide Filters' : 'Search'}
          </Button>
        </div>
      </div>

      {/* User Selection Card */}
      <Card className="border-2 border-purple-200 shadow-lg">
        <CardHeader className="py-4">
          <CardTitle className="text-lg font-bold text-gray-800 flex items-center gap-2">
            <Search className="h-5 w-5 text-purple-600" />
            Select Merchant
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <Label className="text-sm font-semibold text-gray-700">Search by Name, ID, or Email</Label>
            <div className="relative">
              <Input
                placeholder="Type to search merchants..."
                value={userSearchTerm}
                onChange={(e) => {
                  setUserSearchTerm(e.target.value)
                  setShowDropdown(true)
                }}
                onFocus={() => setShowDropdown(true)}
                className="h-9 border-2 pr-10"
              />
              <Search className="absolute right-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
              
              {/* Dropdown */}
              {showDropdown && filteredUsers.length > 0 && (
                <div className="absolute z-10 w-full mt-1 bg-white border-2 border-gray-200 rounded-lg shadow-lg max-h-60 overflow-y-auto">
                  {loadingUsers ? (
                    <div className="p-4 text-center text-gray-500 text-sm">Loading users...</div>
                  ) : (
                    filteredUsers.map((user) => (
                      <button
                        key={user.merchant_id}
                        onClick={() => handleSelectUser(user)}
                        className="w-full text-left px-4 py-3 hover:bg-purple-50 border-b border-gray-100 last:border-b-0 transition-colors"
                      >
                        <div className="flex items-center gap-3">
                          <div className="p-2 bg-purple-100 rounded-full">
                            <User className="h-4 w-4 text-purple-600" />
                          </div>
                          <div>
                            <p className="font-semibold text-gray-900 text-sm">{user.full_name}</p>
                            <p className="text-xs text-gray-500">ID: {user.merchant_id} • {user.email}</p>
                          </div>
                        </div>
                      </button>
                    ))
                  )}
                </div>
              )}
            </div>
            
            {selectedUser && (
              <Card className="border-2 border-purple-200 mt-3">
                <CardContent className="pt-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="p-3 bg-purple-100 rounded-full">
                        <User className="h-5 w-5 text-purple-600" />
                      </div>
                      <div>
                        <p className="text-xs text-gray-600 font-medium">Selected Merchant</p>
                        <p className="text-base font-bold text-gray-900">{selectedUser.full_name}</p>
                        <p className="text-xs text-gray-500">ID: {selectedUser.merchant_id} • {selectedUser.email}</p>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="text-xs text-gray-600 font-medium">Wallet Balance</p>
                      <p className="text-xl font-bold text-emerald-600">{formatCurrency(walletBalance)}</p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Search Filters */}
      {showFilters && selectedUser && (
        <Card className="border-2 border-gray-200 shadow-lg">
          <CardHeader className="py-4">
            <CardTitle className="text-lg font-bold text-gray-800">Search Filters</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-6 gap-4">
              <div className="md:col-span-1 lg:col-span-2">
                <Label className="text-sm font-semibold text-gray-700 mb-1.5 block">From Date</Label>
                <Input
                  type="date"
                  value={fromDate}
                  onChange={(e) => setFromDate(e.target.value)}
                  className="h-9 border-2"
                />
              </div>
              <div className="md:col-span-1 lg:col-span-2">
                <Label className="text-sm font-semibold text-gray-700 mb-1.5 block">To Date</Label>
                <Input
                  type="date"
                  value={toDate}
                  onChange={(e) => setToDate(e.target.value)}
                  className="h-9 border-2"
                />
              </div>
              <div className="md:col-span-1 lg:col-span-1">
                <Label className="text-sm font-semibold text-gray-700 mb-1.5 block">Transaction Type</Label>
                <select
                  value={txnTypeFilter}
                  onChange={(e) => setTxnTypeFilter(e.target.value)}
                  className="flex h-9 w-full rounded-md border-2 border-gray-300 bg-white px-3 py-1 text-sm font-medium shadow-sm"
                >
                  <option value="">All</option>
                  <option value="TOPUP">Fund Topped Up</option>
                  <option value="FETCH">Fund Fetched</option>
                  <option value="SETTLEMENT">Settlement from Unsettled</option>
                  <option value="FUND_REQUEST">Fund Request Rejected</option>
                </select>
              </div>
              <div className="flex gap-2 md:col-span-2 lg:col-span-1 items-end">
                <Button 
                  onClick={handleSearch}
                  className="flex-1 h-9 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 text-white font-semibold text-sm"
                >
                  <Search className="h-4 w-4 mr-2" />
                  Search
                </Button>
                <Button 
                  onClick={handleReset}
                  variant="outline"
                  className="flex-1 h-9 border-2 font-semibold text-sm"
                >
                  Reset
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Transaction Table - Only show when user is selected */}
      {selectedUser ? (
        <Card className="border-2 border-gray-200 shadow-lg">
          <CardHeader className="py-4">
            <CardTitle className="text-lg font-bold text-gray-800">Transactions</CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            {loading ? (
              <div className="flex items-center justify-center py-12">
                <div className="text-center">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-600 mx-auto"></div>
                  <p className="mt-4 text-gray-600">Loading transactions...</p>
                </div>
              </div>
            ) : (
              <>
                {/* Table Controls */}
                <div className="flex items-center justify-between p-4 border-b">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-medium">Show</span>
                    <select
                      value={entriesPerPage}
                      onChange={(e) => setEntriesPerPage(Number(e.target.value))}
                      className="flex h-9 w-20 rounded-md border-2 border-gray-300 bg-white px-3 py-1 text-sm font-medium shadow-sm"
                    >
                      <option value={10}>10</option>
                      <option value={25}>25</option>
                      <option value={50}>50</option>
                      <option value={100}>100</option>
                    </select>
                    <span className="text-sm font-medium">entries</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-medium">Search:</span>
                    <Input
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                      className="w-64 h-9 border-2"
                      placeholder="Search..."
                    />
                  </div>
                </div>

                {/* Table */}
                <div className="overflow-x-auto">
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead className="font-bold text-xs">TXN ID</TableHead>
                        <TableHead className="font-bold text-xs">TYPE</TableHead>
                        <TableHead className="font-bold text-xs">STATUS</TableHead>
                        <TableHead className="font-bold text-xs">AMOUNT</TableHead>
                        <TableHead className="font-bold text-xs">DESCRIPTION</TableHead>
                        <TableHead className="font-bold text-xs">ADMIN ID</TableHead>
                        <TableHead className="font-bold text-xs">DATE & TIME</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {filteredTransactions.length === 0 ? (
                        <TableRow>
                          <TableCell colSpan={7} className="text-center py-8 text-gray-500">
                            No transactions found
                          </TableCell>
                        </TableRow>
                      ) : (
                        currentTransactions.map((txn) => (
                          <TableRow key={txn.id} className="hover:bg-gray-50">
                            <TableCell className="font-mono text-xs">{txn.txn_id}</TableCell>
                            <TableCell>
                              <span className={`px-2 py-1 rounded text-xs font-medium ${
                                txn.txn_type === 'TOPUP' 
                                  ? 'bg-emerald-100 text-emerald-700' 
                                  : txn.txn_type === 'FETCH'
                                  ? 'bg-orange-100 text-orange-700'
                                  : txn.txn_type === 'SETTLEMENT'
                                  ? 'bg-purple-100 text-purple-700'
                                  : 'bg-blue-100 text-blue-700'
                              }`}>
                                {txn.txn_type === 'TOPUP' ? 'TOPPED UP' : 
                                 txn.txn_type === 'FETCH' ? 'FETCHED' : 
                                 txn.txn_type === 'SETTLEMENT' ? 'SETTLEMENT' :
                                 'FUND REQUEST'}
                              </span>
                            </TableCell>
                            <TableCell>
                              <span className={`px-2 py-1 rounded text-xs font-medium ${
                                txn.status === 'APPROVED' || txn.status === 'COMPLETED'
                                  ? 'bg-green-100 text-green-700' 
                                  : 'bg-red-100 text-red-700'
                              }`}>
                                {txn.status}
                              </span>
                            </TableCell>
                            <TableCell className="font-semibold text-sm">{formatCurrency(txn.amount)}</TableCell>
                            <TableCell className="max-w-xs text-sm">{txn.description}</TableCell>
                            <TableCell className="text-xs">{txn.admin_id || '-'}</TableCell>
                            <TableCell className="whitespace-nowrap text-sm">{formatDateTime(txn.created_at)}</TableCell>
                          </TableRow>
                        ))
                      )}
                    </TableBody>
                  </Table>
                </div>

                {/* Pagination */}
                {filteredTransactions.length > 0 && (
                  <div className="flex items-center justify-between p-4 border-t">
                    <div className="text-sm text-gray-600 font-medium">
                      Showing {startIndex + 1} to {Math.min(endIndex, filteredTransactions.length)} of {filteredTransactions.length} entries
                    </div>
                    <div className="flex gap-2">
                      <Button 
                        variant="outline" 
                        size="sm" 
                        onClick={handlePrevious}
                        disabled={currentPage === 1}
                        className="text-sm font-semibold"
                      >
                        Previous
                      </Button>
                      <Button 
                        variant="outline" 
                        size="sm" 
                        onClick={handleNext}
                        disabled={currentPage === totalPages}
                        className="text-sm font-semibold"
                      >
                        Next
                      </Button>
                    </div>
                  </div>
                )}
              </>
            )}
          </CardContent>
        </Card>
      ) : (
        /* Empty State */
        <Card className="border-2 border-dashed border-gray-300">
          <CardContent className="py-12">
            <div className="text-center">
              <Wallet className="h-16 w-16 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-gray-700 mb-2">No Merchant Selected</h3>
              <p className="text-sm text-gray-500">
                Please select a merchant from the dropdown above to view their wallet statement
              </p>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
