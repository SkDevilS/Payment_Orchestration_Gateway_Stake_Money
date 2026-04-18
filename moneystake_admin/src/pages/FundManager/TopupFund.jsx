import { useState, useEffect } from 'react'
import { Card, CardContent } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { IndianRupee, Eye, EyeOff } from 'lucide-react'
import { toast } from 'sonner'
import adminAPI from '@/api/admin_api'

export default function TopupFund() {
  const [selectedUser, setSelectedUser] = useState('')
  const [users, setUsers] = useState([])
  const [amount, setAmount] = useState('')
  const [tpin, setTpin] = useState('')
  const [showTpin, setShowTpin] = useState(false)
  const [loading, setLoading] = useState(false)
  const [walletBalance, setWalletBalance] = useState({ main_balance: 0 })

  useEffect(() => {
    fetchUsers()
    fetchWalletBalance()
  }, [])

  const fetchUsers = async () => {
    try {
      const response = await adminAPI.getAllUsers()
      if (response.success) {
        const userList = response.users || response.data || []
        setUsers(Array.isArray(userList) ? userList : [])
      } else {
        setUsers([])
      }
    } catch (error) {
      console.error('Error fetching users:', error)
      setUsers([])
    }
  }

  const fetchWalletBalance = async () => {
    try {
      const response = await adminAPI.getAdminWalletOverview()
      if (response.success && response.data) {
        setWalletBalance(response.data)
      } else {
        setWalletBalance({ main_balance: 0 })
      }
    } catch (error) {
      console.error('Error fetching wallet balance:', error)
      setWalletBalance({ main_balance: 0 })
    }
  }

  const handleTopup = async (e) => {
    e.preventDefault()
    
    if (!selectedUser) {
      toast.error('Please select a user')
      return
    }
    
    if (!amount || parseFloat(amount) <= 0) {
      toast.error('Please enter a valid amount')
      return
    }
    
    if (!tpin || tpin.length !== 6) {
      toast.error('Please enter a valid 6-digit TPIN')
      return
    }
    
    const balance = walletBalance?.main_balance || 0
    if (parseFloat(amount) > balance) {
      toast.error('Insufficient balance in admin wallet')
      return
    }
    
    setLoading(true)
    
    try {
      const response = await adminAPI.topupFund({
        merchant_id: selectedUser,
        amount: parseFloat(amount),
        tpin: tpin
      })
      
      if (response.success) {
        toast.success(`Topup of ₹${parseFloat(amount).toLocaleString()} completed successfully!`)
        setSelectedUser('')
        setAmount('')
        setTpin('')
        fetchWalletBalance()
      } else {
        toast.error(response.message || 'Topup failed')
      }
    } catch (error) {
      toast.error(error.message || 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setSelectedUser('')
    setAmount('')
    setTpin('')
    toast.info('Form reset')
  }

  return (
    <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div>
        <h1 className="text-3xl font-bold bg-gradient-to-r from-purple-600 via-indigo-600 to-blue-600 bg-clip-text text-transparent mb-1">TopUp Fund</h1>
        <p className="text-gray-600 text-sm font-medium">Add funds to merchant wallet</p>
      </div>

      {/* Wallet Balance Card */}
      <Card className="border-2 border-purple-200 hover:shadow-lg transition-all">
        <CardContent className="pt-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-gray-600 font-medium mb-1">Admin Wallet Balance</p>
              <p className="text-2xl font-bold text-purple-600">₹{(walletBalance?.main_balance || 0).toLocaleString()}</p>
            </div>
            <div className="bg-purple-100 p-3 rounded-full">
              <IndianRupee className="h-6 w-6 text-purple-600" />
            </div>
          </div>
        </CardContent>
      </Card>

      {/* TopUp Form */}
      <Card className="border-2 border-gray-200 shadow-lg">
        <CardContent className="pt-5">
          <form onSubmit={handleTopup} className="space-y-4">
            {/* Select User */}
            <div>
              <Label className="text-sm font-semibold text-gray-700 mb-1.5 block">Select User</Label>
              <select
                value={selectedUser}
                onChange={(e) => setSelectedUser(e.target.value)}
                className="flex h-9 w-full rounded-md border-2 border-gray-300 bg-white px-3 py-1 text-sm font-medium shadow-sm focus:border-purple-500 focus:ring-2 focus:ring-purple-200"
                required
              >
                <option value="">Select User</option>
                {users.map((user) => (
                  <option key={user.merchant_id} value={user.merchant_id}>
                    {user.full_name} ({user.merchant_id})
                  </option>
                ))}
              </select>
            </div>

            {/* Amount and TPIN */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <Label className="text-sm font-semibold text-gray-700 mb-1.5 block">TopUp Amount</Label>
                <Input
                  type="number"
                  placeholder="Amount"
                  value={amount}
                  onChange={(e) => setAmount(e.target.value)}
                  className="h-9 border-2 text-sm"
                  required
                  min="1"
                  step="0.01"
                />
              </div>

              <div>
                <Label className="text-sm font-semibold text-gray-700 mb-1.5 block">TPIN</Label>
                <div className="relative">
                  <Input
                    type={showTpin ? 'text' : 'password'}
                    placeholder="TPIN"
                    value={tpin}
                    onChange={(e) => setTpin(e.target.value)}
                    className="h-9 border-2 text-sm pr-10"
                    required
                    maxLength="6"
                    pattern="[0-9]{6}"
                  />
                  <button
                    type="button"
                    onClick={() => setShowTpin(!showTpin)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-700"
                  >
                    {showTpin ? (
                      <EyeOff className="h-4 w-4" />
                    ) : (
                      <Eye className="h-4 w-4" />
                    )}
                  </button>
                </div>
              </div>
            </div>

            {/* Buttons */}
            <div className="flex gap-3 pt-2">
              <Button
                type="submit"
                disabled={loading}
                className="bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 text-white font-semibold text-sm h-9"
              >
                {loading ? 'Processing...' : 'TopUp'}
              </Button>
              <Button
                type="button"
                onClick={handleReset}
                variant="outline"
                className="border-2 font-semibold text-sm h-9"
              >
                Reset
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}
