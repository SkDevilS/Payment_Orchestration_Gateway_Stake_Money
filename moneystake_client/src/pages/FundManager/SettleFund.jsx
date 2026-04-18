import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Badge } from '@/components/ui/badge'
import { Building, Eye, EyeOff, RefreshCw, Wallet, Shield } from 'lucide-react'
import { toast } from 'sonner'
import { clientAPI } from '@/api/client_api'
import { formatCurrency, formatDateTime } from '@/lib/utils'

export default function SettleFund() {
  const [banks, setBanks] = useState([])
  const [selectedBank, setSelectedBank] = useState('')
  const [amount, setAmount] = useState('')
  const [tpin, setTpin] = useState('')
  const [showTpin, setShowTpin] = useState(false)
  const [loading, setLoading] = useState(false)
  const [loadingBanks, setLoadingBanks] = useState(true)
  const [walletBalance, setWalletBalance] = useState(0)
  const [transactions, setTransactions] = useState([])

  useEffect(() => {
    fetchBanks()
    fetchWalletBalance()
    fetchTransactions()
  }, [])

  const fetchBanks = async () => {
    try {
      setLoadingBanks(true)
      const response = await clientAPI.getMerchantBanks()
      console.log('Banks API response:', response)
      if (response.success) {
        const bankList = response.banks || response.data || []
        console.log('Bank list:', bankList)
        const activeBanks = bankList.filter(bank => bank.is_active)
        console.log('Active banks:', activeBanks)
        setBanks(activeBanks)
      } else {
        toast.error('Failed to load bank accounts')
      }
    } catch (error) {
      console.error('Error fetching banks:', error)
      toast.error('Failed to load bank accounts')
    } finally {
      setLoadingBanks(false)
    }
  }

  const fetchWalletBalance = async () => {
    try {
      const response = await clientAPI.getWalletOverview()
      if (response.success) {
        setWalletBalance(response.data.balance || 0)
      }
    } catch (error) {
      console.error('Error fetching wallet balance:', error)
    }
  }

  const fetchTransactions = async () => {
    try {
      const response = await clientAPI.getClientWalletStatement()
      if (response.success) {
        setTransactions(response.data)
      }
    } catch (error) {
      console.error('Error fetching transactions:', error)
    }
  }

  const handleSettle = async (e) => {
    e.preventDefault()
    
    if (!selectedBank) {
      toast.error('Please select a bank account')
      return
    }
    
    if (!amount || parseFloat(amount) <= 0) {
      toast.error('Please enter a valid amount')
      return
    }
    
    if (parseFloat(amount) > walletBalance) {
      toast.error('Insufficient balance in wallet')
      return
    }
    
    if (!tpin || tpin.length !== 6) {
      toast.error('Please enter a valid 6-digit TPIN')
      return
    }
    
    setLoading(true)
    
    try {
      const response = await clientAPI.settleFund({
        bank_id: selectedBank,
        amount: parseFloat(amount),
        tpin: tpin
      })
      
      if (response.success) {
        const chargeInfo = response.charges 
          ? ` Charges: ₹${response.charges}, Amount to Bank: ₹${response.net_amount}` 
          : ''
        toast.success(`Settlement initiated!${chargeInfo}`)
        setSelectedBank('')
        setAmount('')
        setTpin('')
        fetchWalletBalance()
        fetchTransactions()
      } else {
        toast.error(response.message || 'Settlement failed')
      }
    } catch (error) {
      toast.error(error.message || 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setSelectedBank('')
    setAmount('')
    setTpin('')
    toast.info('Form reset')
  }

  return (
    <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div>
        <h1 className="text-3xl font-bold bg-gradient-to-r from-emerald-600 via-teal-600 to-emerald-700 bg-clip-text text-transparent mb-1">
          Settle Fund
        </h1>
        <p className="text-gray-600 text-sm font-medium">Transfer funds from wallet to your bank account</p>
      </div>

      <Card className="bg-gradient-to-br from-emerald-500 to-teal-600 text-white border-0 shadow-lg">
        <CardContent className="pt-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-emerald-100 text-sm mb-1 font-medium">Available Wallet Balance</p>
              <p className="text-4xl font-bold">₹{walletBalance.toLocaleString()}</p>
            </div>
            <div className="bg-white/20 p-4 rounded-full backdrop-blur-sm">
              <Wallet className="h-10 w-10" />
            </div>
          </div>
        </CardContent>
      </Card>

      <Card className="border-2 border-emerald-100 shadow-lg">
        <CardHeader className="bg-gradient-to-r from-emerald-50 to-teal-50 border-b-2 border-emerald-100">
          <CardTitle className="flex items-center gap-2 text-emerald-900">
            <Building className="h-5 w-5" />
            Settle Fund to Bank Account
          </CardTitle>
        </CardHeader>
        <CardContent className="pt-6">
          <form onSubmit={handleSettle} className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-2">
                <Label className="text-sm font-semibold text-gray-700">Select Bank Account *</Label>
                {loadingBanks ? (
                  <div className="flex h-11 w-full rounded-lg border-2 border-gray-300 bg-gray-50 px-4 py-2 text-sm items-center text-gray-500">
                    Loading banks...
                  </div>
                ) : banks.length === 0 ? (
                  <div className="flex h-11 w-full rounded-lg border-2 border-gray-300 bg-gray-50 px-4 py-2 text-sm items-center text-gray-500">
                    No bank accounts found. Please add a bank in Settings → Bank Management.
                  </div>
                ) : (
                  <select
                    value={selectedBank}
                    onChange={(e) => setSelectedBank(e.target.value)}
                    className="flex h-11 w-full rounded-lg border-2 border-gray-300 bg-white px-4 py-2 text-sm shadow-sm transition-all focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 hover:border-emerald-300"
                    required
                  >
                    <option value="">-- Select Bank Account --</option>
                    {banks.map((bank) => (
                      <option key={bank.id} value={bank.id}>
                        {bank.bank_name} - {bank.account_holder_name} - ****{bank.account_number.slice(-4)}
                      </option>
                    ))}
                  </select>
                )}
              </div>

              <div className="space-y-2">
                <Label className="text-sm font-semibold text-gray-700">Amount *</Label>
                <Input
                  type="number"
                  placeholder="0.00"
                  value={amount}
                  onChange={(e) => setAmount(e.target.value)}
                  className="h-11 text-sm border-2 focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500"
                  required
                  min="1"
                  step="0.01"
                  max={walletBalance}
                />
              </div>

              <div className="space-y-2">
                <Label className="text-sm font-semibold text-gray-700">Transaction PIN *</Label>
                <div className="relative">
                  <Input
                    type={showTpin ? 'text' : 'password'}
                    placeholder="Enter 6-digit TPIN"
                    value={tpin}
                    onChange={(e) => setTpin(e.target.value.replace(/\D/g, '').slice(0, 6))}
                    className="h-11 text-sm pr-12 border-2 focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500"
                    required
                    maxLength="6"
                    pattern="[0-9]{6}"
                  />
                  <button
                    type="button"
                    onClick={() => setShowTpin(!showTpin)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-emerald-600 transition-colors"
                  >
                    {showTpin ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </button>
                </div>
              </div>
            </div>

            <div className="flex gap-3">
              <Button
                type="submit"
                disabled={loading}
                className="bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700 text-white px-8 h-11 shadow-md hover:shadow-lg transition-all font-semibold"
              >
                {loading ? 'Processing...' : 'Settle Fund'}
              </Button>
              <Button
                type="button"
                onClick={handleReset}
                variant="outline"
                className="border-2 border-gray-300 hover:bg-gray-100 text-gray-700 px-8 h-11 font-semibold"
              >
                Reset
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>

      <Card className="bg-gradient-to-br from-blue-50 to-indigo-50 border-2 border-blue-200 shadow-md">
        <CardContent className="pt-6">
          <div className="flex items-start gap-3">
            <Shield className="h-5 w-5 text-blue-600 mt-0.5 flex-shrink-0" />
            <div>
              <h3 className="font-bold text-blue-900 mb-2">Important Information</h3>
              <ul className="text-sm text-blue-800 space-y-1.5">
                <li className="flex items-start gap-2">
                  <span className="text-blue-600 mt-1">•</span>
                  <span>Payout charges will be deducted from the settlement amount as per your scheme</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-blue-600 mt-1">•</span>
                  <span>Example: If you settle ₹100 with ₹10 charges, ₹100 is deducted from wallet and ₹90 goes to bank</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-blue-600 mt-1">•</span>
                  <span>Funds will be transferred to your selected bank account</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-blue-600 mt-1">•</span>
                  <span>TPIN is required for security verification</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-blue-600 mt-1">•</span>
                  <span>Settlement may take 1-2 business days</span>
                </li>
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
