import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Wallet, TrendingUp, TrendingDown, RefreshCw, DollarSign, Search, User, Calendar, CreditCard } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import adminAPI from '@/api/admin_api'
import { toast } from 'sonner'

export default function MerchantWalletSummary() {
  const [loading, setLoading] = useState(false)
  const [loadingUsers, setLoadingUsers] = useState(true)
  const [users, setUsers] = useState([])
  const [filteredUsers, setFilteredUsers] = useState([])
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedUser, setSelectedUser] = useState(null)
  const [showDropdown, setShowDropdown] = useState(false)
  const [fromDate, setFromDate] = useState('')
  const [toDate, setToDate] = useState('')
  const [summaryData, setSummaryData] = useState(null)

  useEffect(() => {
    loadUsers()
  }, [])

  useEffect(() => {
    if (searchTerm) {
      const filtered = users.filter(user => 
        user.full_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        user.merchant_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
        user.email.toLowerCase().includes(searchTerm.toLowerCase())
      )
      setFilteredUsers(filtered)
    } else {
      setFilteredUsers(users)
    }
  }, [searchTerm, users])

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
        toast.error(response.message || 'Failed to load users')
      }
    } catch (error) {
      console.error('Load users error:', error)
      setUsers([])
      setFilteredUsers([])
      
      if (error.message && (error.message.includes('401') || error.message.includes('token') || error.message.includes('unauthorized'))) {
        toast.error('Session expired. Please login again.')
      } else {
        toast.error('Failed to load users. Please check if backend is running.')
      }
    } finally {
      setLoadingUsers(false)
    }
  }

  const loadWalletSummary = async (merchantId, filters = {}) => {
    try {
      setLoading(true)
      const response = await adminAPI.getMerchantWalletSummary(merchantId, filters)
      
      if (response.success && response.data) {
        setSummaryData(response.data)
      } else {
        setSummaryData(null)
        toast.error(response.message || 'Failed to load wallet summary')
      }
    } catch (error) {
      console.error('Wallet summary error:', error)
      setSummaryData(null)
      
      if (error.message && (error.message.includes('401') || error.message.includes('token') || error.message.includes('unauthorized'))) {
        toast.error('Session expired. Please login again.')
      } else {
        toast.error('Failed to load wallet summary. Please check if backend is running.')
      }
    } finally {
      setLoading(false)
    }
  }

  const handleSelectUser = (user) => {
    setSelectedUser(user)
    setSearchTerm(user.full_name)
    setShowDropdown(false)
    loadWalletSummary(user.merchant_id, { from_date: fromDate, to_date: toDate })
  }

  const handleApplyDateFilter = () => {
    if (selectedUser) {
      loadWalletSummary(selectedUser.merchant_id, { from_date: fromDate, to_date: toDate })
    } else {
      toast.error('Please select a merchant first')
    }
  }

  const handleClearFilters = () => {
    setFromDate('')
    setToDate('')
    if (selectedUser) {
      loadWalletSummary(selectedUser.merchant_id, {})
    }
  }

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 2
    }).format(amount)
  }

  return (
    <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-purple-600 via-indigo-600 to-blue-600 bg-clip-text text-transparent mb-1">
            Wallet Summary
          </h1>
          <p className="text-gray-600 text-sm font-medium">
            View comprehensive merchant wallet summary with payin/payout breakdown
          </p>
        </div>
        {selectedUser && (
          <Button onClick={() => loadWalletSummary(selectedUser.merchant_id, { from_date: fromDate, to_date: toDate })} variant="outline" className="border-2 font-semibold text-sm h-9">
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </Button>
        )}
      </div>

      {/* Merchant Selection Card */}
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
                value={searchTerm}
                onChange={(e) => {
                  setSearchTerm(e.target.value)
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
                </CardContent>
              </Card>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Date Filter Card */}
      {selectedUser && (
        <Card className="border-2 border-blue-200 shadow-lg">
          <CardHeader className="py-4">
            <CardTitle className="text-lg font-bold text-gray-800 flex items-center gap-2">
              <Calendar className="h-5 w-5 text-blue-600" />
              Date Filter
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              <div>
                <Label className="text-sm font-semibold text-gray-700 mb-2 block">From Date</Label>
                <Input
                  type="date"
                  value={fromDate}
                  onChange={(e) => setFromDate(e.target.value)}
                  className="h-9 border-2"
                />
              </div>
              <div>
                <Label className="text-sm font-semibold text-gray-700 mb-2 block">To Date</Label>
                <Input
                  type="date"
                  value={toDate}
                  onChange={(e) => setToDate(e.target.value)}
                  className="h-9 border-2"
                />
              </div>
              <div className="flex items-end gap-2">
                <Button onClick={handleApplyDateFilter} className="h-9 flex-1 bg-blue-600 hover:bg-blue-700 text-white font-semibold">
                  Apply Filter
                </Button>
                <Button onClick={handleClearFilters} variant="outline" className="h-9 border-2 font-semibold">
                  Clear
                </Button>
              </div>
            </div>
            {(fromDate || toDate) && (
              <div className="mt-3 p-2 bg-blue-50 border border-blue-200 rounded-md">
                <p className="text-xs text-blue-700 font-medium">
                  {fromDate && toDate ? `Showing data from ${fromDate} to ${toDate}` : 
                   fromDate ? `Showing data from ${fromDate}` : 
                   `Showing data until ${toDate}`}
                </p>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Summary Data - Only show when user is selected */}
      {selectedUser && (
        <>
          {loading ? (
            <div className="flex items-center justify-center h-64">
              <div className="text-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-600 mx-auto"></div>
                <p className="mt-4 text-gray-600">Loading wallet summary...</p>
              </div>
            </div>
          ) : summaryData ? (
            <>
              {/* Wallet Balance Cards */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Card className="border-2 border-green-200 hover:shadow-lg transition-all">
                  <CardContent className="pt-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-xs text-gray-600 font-medium mb-1">Settled Wallet Balance</p>
                        <p className="text-2xl font-bold text-green-600">{formatCurrency(summaryData.settled_balance)}</p>
                        <p className="text-xs text-gray-500 mt-1">Available for payout</p>
                      </div>
                      <div className="bg-green-100 p-3 rounded-full">
                        <Wallet className="h-5 w-5 text-green-600" />
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card className="border-2 border-orange-200 hover:shadow-lg transition-all">
                  <CardContent className="pt-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-xs text-gray-600 font-medium mb-1">Unsettled Wallet Balance</p>
                        <p className="text-2xl font-bold text-orange-600">{formatCurrency(summaryData.unsettled_balance)}</p>
                        <p className="text-xs text-gray-500 mt-1">Pending settlement</p>
                      </div>
                      <div className="bg-orange-100 p-3 rounded-full">
                        <CreditCard className="h-5 w-5 text-orange-600" />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>

              {/* PayIN Summary */}
              <Card className="border-2 border-emerald-200 shadow-lg">
                <CardHeader className="bg-gradient-to-r from-emerald-50 to-green-50 border-b-2 border-emerald-200 py-3">
                  <CardTitle className="text-lg font-bold text-gray-800 flex items-center gap-2">
                    <TrendingUp className="h-5 w-5 text-emerald-600" />
                    PayIN Summary
                  </CardTitle>
                </CardHeader>
                <CardContent className="pt-4">
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <Card className="border-2 border-emerald-200 hover:shadow-md transition-all">
                      <CardContent className="pt-4">
                        <div>
                          <p className="text-xs text-gray-600 font-medium mb-1">Total PayIN (Before Charges)</p>
                          <p className="text-xl font-bold text-emerald-700">{formatCurrency(summaryData.payin.total_without_charges)}</p>
                          <p className="text-xs text-gray-500 mt-1">{summaryData.payin.count} transactions</p>
                        </div>
                      </CardContent>
                    </Card>

                    <Card className="border-2 border-red-200 hover:shadow-md transition-all">
                      <CardContent className="pt-4">
                        <div>
                          <p className="text-xs text-gray-600 font-medium mb-1">Total PayIN Charges</p>
                          <p className="text-xl font-bold text-red-600">-{formatCurrency(summaryData.payin.total_charges)}</p>
                          <p className="text-xs text-gray-500 mt-1">Deducted charges</p>
                        </div>
                      </CardContent>
                    </Card>

                    <Card className="border-2 border-green-200 hover:shadow-md transition-all">
                      <CardContent className="pt-4">
                        <div>
                          <p className="text-xs text-gray-600 font-medium mb-1">Total PayIN (After Charges)</p>
                          <p className="text-xl font-bold text-green-700">{formatCurrency(summaryData.payin.total_with_charges)}</p>
                          <p className="text-xs text-gray-500 mt-1">Net amount received</p>
                        </div>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>

              {/* PayOUT Summary */}
              <Card className="border-2 border-blue-200 shadow-lg">
                <CardHeader className="bg-gradient-to-r from-blue-50 to-indigo-50 border-b-2 border-blue-200 py-3">
                  <CardTitle className="text-lg font-bold text-gray-800 flex items-center gap-2">
                    <TrendingDown className="h-5 w-5 text-blue-600" />
                    PayOUT Summary
                  </CardTitle>
                </CardHeader>
                <CardContent className="pt-4">
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <Card className="border-2 border-blue-200 hover:shadow-md transition-all">
                      <CardContent className="pt-4">
                        <div>
                          <p className="text-xs text-gray-600 font-medium mb-1">Total PayOUT (Before Charges)</p>
                          <p className="text-xl font-bold text-blue-700">{formatCurrency(summaryData.payout.total_without_charges)}</p>
                          <p className="text-xs text-gray-500 mt-1">{summaryData.payout.count} transactions</p>
                        </div>
                      </CardContent>
                    </Card>

                    <Card className="border-2 border-red-200 hover:shadow-md transition-all">
                      <CardContent className="pt-4">
                        <div>
                          <p className="text-xs text-gray-600 font-medium mb-1">Total PayOUT Charges</p>
                          <p className="text-xl font-bold text-red-600">+{formatCurrency(summaryData.payout.total_charges)}</p>
                          <p className="text-xs text-gray-500 mt-1">Added charges</p>
                        </div>
                      </CardContent>
                    </Card>

                    <Card className="border-2 border-indigo-200 hover:shadow-md transition-all">
                      <CardContent className="pt-4">
                        <div>
                          <p className="text-xs text-gray-600 font-medium mb-1">Total PayOUT (After Charges)</p>
                          <p className="text-xl font-bold text-indigo-700">{formatCurrency(summaryData.payout.total_with_charges)}</p>
                          <p className="text-xs text-gray-500 mt-1">Total deducted from wallet</p>
                        </div>
                      </CardContent>
                    </Card>
                  </div>
                </CardContent>
              </Card>
            </>
          ) : null}
        </>
      )}

      {/* Empty State */}
      {!selectedUser && !loadingUsers && (
        <Card className="border-2 border-dashed border-gray-300">
          <CardContent className="py-12">
            <div className="text-center">
              <Wallet className="h-16 w-16 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-gray-700 mb-2">No Merchant Selected</h3>
              <p className="text-sm text-gray-500">
                Please select a merchant from the dropdown above to view their comprehensive wallet summary
              </p>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
