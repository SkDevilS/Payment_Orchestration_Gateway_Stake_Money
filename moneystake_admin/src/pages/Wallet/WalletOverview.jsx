import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Wallet, TrendingUp, TrendingDown, RefreshCw, DollarSign, Search, User } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import adminAPI from '@/api/admin_api'
import { toast } from 'sonner'

export default function WalletOverview() {
  const [loading, setLoading] = useState(false)
  const [loadingUsers, setLoadingUsers] = useState(true)
  const [users, setUsers] = useState([])
  const [filteredUsers, setFilteredUsers] = useState([])
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedUser, setSelectedUser] = useState(null)
  const [showDropdown, setShowDropdown] = useState(false)
  const [walletData, setWalletData] = useState({
    balance: 0,
    payinAmount: 0,
    payoutAmount: 0
  })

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
      
      // Check if it's an authentication error
      if (error.message && (error.message.includes('401') || error.message.includes('token') || error.message.includes('unauthorized'))) {
        toast.error('Session expired. Please login again.')
      } else {
        toast.error('Failed to load users. Please check if backend is running.')
      }
    } finally {
      setLoadingUsers(false)
    }
  }

  const loadWalletData = async (merchantId) => {
    try {
      setLoading(true)
      const response = await adminAPI.getMerchantWalletOverview(merchantId)
      
      if (response.success && response.data) {
        setWalletData({
          balance: response.data.balance || 0,              // Wallet balance from fund requests
          payinAmount: response.data.payin_amount || 0,     // Net PayIN amount
          payoutAmount: response.data.total_settlements || 0 // Total settlements
        })
      } else {
        setWalletData({
          balance: 0,
          payinAmount: 0,
          payoutAmount: 0
        })
        toast.error(response.message || 'Failed to load wallet data')
      }
    } catch (error) {
      console.error('Wallet data error:', error)
      setWalletData({
        balance: 0,
        payinAmount: 0,
        payoutAmount: 0
      })
      
      // Check if it's an authentication error
      if (error.message && (error.message.includes('401') || error.message.includes('token') || error.message.includes('unauthorized'))) {
        toast.error('Session expired. Please login again.')
      } else {
        toast.error('Failed to load wallet data. Please check if backend is running.')
      }
    } finally {
      setLoading(false)
    }
  }

  const handleSelectUser = (user) => {
    setSelectedUser(user)
    setSearchTerm(user.full_name)
    setShowDropdown(false)
    loadWalletData(user.merchant_id)
  }

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0
    }).format(amount)
  }

  return (
    <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-purple-600 via-indigo-600 to-blue-600 bg-clip-text text-transparent mb-1">Wallet Overview</h1>
          <p className="text-gray-600 text-sm font-medium">View merchant wallet balance and transaction summary</p>
        </div>
        {selectedUser && (
          <Button onClick={() => loadWalletData(selectedUser.merchant_id)} variant="outline" className="border-2 font-semibold text-sm h-9">
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </Button>
        )}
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

      {/* Wallet Data - Only show when user is selected */}
      {selectedUser && (
        <>
          {loading ? (
            <div className="flex items-center justify-center h-64">
              <div className="text-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-600 mx-auto"></div>
                <p className="mt-4 text-gray-600">Loading wallet data...</p>
              </div>
            </div>
          ) : (
            <>
              {/* Wallet Balance Cards */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {/* Wallet Balance */}
                <Card className="border-2 border-emerald-200 hover:shadow-lg transition-all">
                  <CardContent className="pt-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-xs text-gray-600 font-medium mb-1">Wallet Balance</p>
                        <p className="text-2xl font-bold text-emerald-600">{formatCurrency(walletData.balance)}</p>
                        <p className="text-xs text-gray-500 mt-1">Available balance</p>
                      </div>
                      <div className="bg-emerald-100 p-3 rounded-full">
                        <DollarSign className="h-5 w-5 text-emerald-600" />
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Payin Amount */}
                <Card className="border-2 border-blue-200 hover:shadow-lg transition-all">
                  <CardContent className="pt-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-xs text-gray-600 font-medium mb-1">Net PayIN Amount</p>
                        <p className="text-2xl font-bold text-blue-600">{formatCurrency(walletData.payinAmount)}</p>
                        <p className="text-xs text-gray-500 mt-1">After charges</p>
                      </div>
                      <div className="bg-blue-100 p-3 rounded-full">
                        <TrendingUp className="h-5 w-5 text-blue-600" />
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Payout Amount */}
                <Card className="border-2 border-orange-200 hover:shadow-lg transition-all">
                  <CardContent className="pt-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-xs text-gray-600 font-medium mb-1">Total Settlements</p>
                        <p className="text-2xl font-bold text-orange-600">{formatCurrency(walletData.payoutAmount)}</p>
                        <p className="text-xs text-gray-500 mt-1">Settled to bank</p>
                      </div>
                      <div className="bg-orange-100 p-3 rounded-full">
                        <TrendingDown className="h-5 w-5 text-orange-600" />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>
            </>
          )}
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
                Please select a merchant from the dropdown above to view their wallet details
              </p>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
