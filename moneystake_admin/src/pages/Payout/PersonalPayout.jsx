import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Wallet, Eye, EyeOff, CreditCard, DollarSign, Shield, Info } from 'lucide-react'
import { toast } from 'sonner'
import adminAPI from '@/api/admin_api'

export default function PersonalPayout() {
  const [banks, setBanks] = useState([])
  const [selectedBank, setSelectedBank] = useState('')
  const [amount, setAmount] = useState('')
  const [tpin, setTpin] = useState('')
  const [showTpin, setShowTpin] = useState(false)
  const [loading, setLoading] = useState(false)
  const [pgPartner, setPgPartner] = useState('')
  const [pgPartners, setPgPartners] = useState([])
  const [loadingPartners, setLoadingPartners] = useState(true)

  useEffect(() => {
    fetchBanks()
    fetchPgPartners()
  }, [])

  const fetchBanks = async () => {
    try {
      const response = await adminAPI.getAdminBanks()
      if (response.success) {
        const bankList = response.banks || []
        setBanks(bankList.filter(bank => bank.is_active))
      }
    } catch (error) {
      console.error('Error fetching banks:', error)
      toast.error('Failed to load bank accounts')
      setBanks([])
    }
  }

  const fetchPgPartners = async () => {
    try {
      setLoadingPartners(true)
      const response = await adminAPI.getAdminPayoutGateways()
      if (response.success) {
        const gateways = response.gateways || []
        const partners = gateways.map(gateway => ({
          value: gateway.id,
          label: gateway.name
        }))
        
        setPgPartners(partners)
        
        if (partners.length > 0) {
          setPgPartner(partners[0].value)
        }
      }
    } catch (error) {
      console.error('Error fetching PG partners:', error)
      toast.error('Failed to load payment gateways')
      setPgPartners([])
    } finally {
      setLoadingPartners(false)
    }
  }

  const handlePayout = async (e) => {
    e.preventDefault()
    
    if (!selectedBank) {
      toast.error('Please select a bank account')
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
    
    setLoading(true)
    
    try {
      const response = await adminAPI.personalPayout({
        bank_id: selectedBank,
        amount: parseFloat(amount),
        tpin: tpin,
        pg_partner: pgPartner
      })
      
      if (response.success) {
        toast.success('Payout processed successfully!')
        setSelectedBank('')
        setAmount('')
        setTpin('')
      } else {
        toast.error(response.message || 'Payout failed')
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
    if (pgPartners.length > 0) {
      setPgPartner(pgPartners[0].value)
    }
    toast.info('Form reset')
  }

  return (
    <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div>
        <h1 className="text-3xl font-bold bg-gradient-to-r from-purple-600 via-pink-600 to-purple-700 bg-clip-text text-transparent mb-1">
          Personal Payout
        </h1>
        <p className="text-gray-600 text-sm font-medium">Withdraw funds to your bank account</p>
      </div>

      <Card className="border-2 border-purple-100 shadow-lg">
        <CardHeader className="bg-gradient-to-r from-purple-50 to-pink-50 border-b-2 border-purple-100">
          <CardTitle className="flex items-center gap-2 text-purple-900">
            <Wallet className="h-5 w-5" />
            Payout Details
          </CardTitle>
        </CardHeader>
        <CardContent className="pt-6">
          <form onSubmit={handlePayout} className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-2">
                <Label className="text-sm font-semibold text-gray-700 flex items-center gap-2">
                  <CreditCard className="h-4 w-4 text-purple-600" />
                  Bank Account *
                </Label>
                <select
                  value={selectedBank}
                  onChange={(e) => setSelectedBank(e.target.value)}
                  className="flex h-11 w-full rounded-lg border-2 border-gray-300 bg-white px-4 py-2 text-sm shadow-sm transition-all focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-purple-500 hover:border-purple-300"
                  required
                >
                  <option value="">Select Bank Account</option>
                  {banks.map((bank) => (
                    <option key={bank.id} value={bank.id}>
                      {bank.bank_name} - {bank.account_number.slice(-4).padStart(bank.account_number.length, '*')}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-2">
                <Label className="text-sm font-semibold text-gray-700 flex items-center gap-2">
                  <DollarSign className="h-4 w-4 text-purple-600" />
                  Amount *
                </Label>
                <Input
                  type="number"
                  placeholder="0.00"
                  value={amount}
                  onChange={(e) => setAmount(e.target.value)}
                  className="h-11 text-sm border-2 focus:ring-2 focus:ring-purple-500 focus:border-purple-500"
                  required
                  min="1"
                  step="0.01"
                />
              </div>

              <div className="space-y-2">
                <Label className="text-sm font-semibold text-gray-700 flex items-center gap-2">
                  <CreditCard className="h-4 w-4 text-purple-600" />
                  Payment Gateway *
                </Label>
                <select
                  value={pgPartner}
                  onChange={(e) => setPgPartner(e.target.value)}
                  className="flex h-11 w-full rounded-lg border-2 border-gray-300 bg-white px-4 py-2 text-sm shadow-sm transition-all focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-purple-500 hover:border-purple-300"
                  required
                  disabled={loadingPartners || pgPartners.length === 0}
                >
                  {loadingPartners ? (
                    <option value="">Loading payment gateways...</option>
                  ) : pgPartners.length === 0 ? (
                    <option value="">No payment gateways configured</option>
                  ) : (
                    <>
                      <option value="">Select Payment Gateway</option>
                      {pgPartners.map((partner) => (
                        <option key={partner.value} value={partner.value}>
                          {partner.label}
                        </option>
                      ))}
                    </>
                  )}
                </select>
                {!loadingPartners && pgPartners.length === 0 && (
                  <p className="text-xs text-red-600 mt-1 flex items-center gap-1">
                    <Info className="h-3 w-3" />
                    Please configure payout service routing in Settings
                  </p>
                )}
              </div>

              <div className="space-y-2">
                <Label className="text-sm font-semibold text-gray-700 flex items-center gap-2">
                  <Shield className="h-4 w-4 text-purple-600" />
                  Transaction PIN *
                </Label>
                <div className="relative">
                  <Input
                    type={showTpin ? 'text' : 'password'}
                    placeholder="Enter 6-digit TPIN"
                    value={tpin}
                    onChange={(e) => setTpin(e.target.value.replace(/\D/g, '').slice(0, 6))}
                    className="h-11 text-sm pr-12 border-2 focus:ring-2 focus:ring-purple-500 focus:border-purple-500"
                    required
                    maxLength="6"
                    pattern="[0-9]{6}"
                  />
                  <button
                    type="button"
                    onClick={() => setShowTpin(!showTpin)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-purple-600 transition-colors"
                  >
                    {showTpin ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </button>
                </div>
              </div>
            </div>

            <div className="flex gap-3 pt-2">
              <Button
                type="submit"
                disabled={loading}
                className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white px-8 h-11 shadow-md hover:shadow-lg transition-all font-semibold"
              >
                {loading ? 'Processing...' : 'Process Payout'}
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
            <Info className="h-5 w-5 text-blue-600 mt-0.5 flex-shrink-0" />
            <div>
              <h3 className="font-bold text-blue-900 mb-2">Important Information</h3>
              <ul className="text-sm text-blue-800 space-y-1.5">
                <li className="flex items-start gap-2">
                  <span className="text-blue-600 mt-1">•</span>
                  <span>Payout charges will be deducted as per your scheme</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-blue-600 mt-1">•</span>
                  <span>Ensure sufficient balance in your wallet</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-blue-600 mt-1">•</span>
                  <span>TPIN is required for security verification</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-blue-600 mt-1">•</span>
                  <span>Transaction will be processed through the selected payment gateway</span>
                </li>
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
