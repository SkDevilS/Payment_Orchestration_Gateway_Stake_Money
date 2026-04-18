import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Wallet, TrendingUp, TrendingDown, RefreshCw, DollarSign } from 'lucide-react'
import { Button } from '@/components/ui/button'
import clientAPI from '@/api/client_api'
import { toast } from 'sonner'

export default function WalletOverview() {
  const [loading, setLoading] = useState(true)
  const [walletData, setWalletData] = useState({
    balance: 0,           // Total topped up by admin (from fund requests)
    totalCredit: 0,       // Total wallet credits
    totalDebit: 0,        // Total wallet debits (settlements)
    payinAmount: 0,       // Net PayIN (after charges)
    grossPayin: 0,        // Gross PayIN
    payinCharges: 0       // PayIN charges
  })

  useEffect(() => {
    loadWalletData()
  }, [])

  const loadWalletData = async () => {
    try {
      setLoading(true)
      const response = await clientAPI.getWalletOverview()
      if (response.success && response.data) {
        setWalletData({
          balance: response.data.balance || 0,              // Total topped up by admin
          totalCredit: response.data.total_credit || 0,     // Total wallet credits
          totalDebit: response.data.total_debit || 0,       // Total settlements
          payinAmount: response.data.payin_amount || 0,     // Net PayIN (after charges)
          grossPayin: response.data.gross_payin || 0,       // Gross PayIN
          payinCharges: response.data.payin_charges || 0    // PayIN charges
        })
      }
    } catch (error) {
      toast.error('Failed to load wallet data')
      console.error('Wallet data error:', error)
    } finally {
      setLoading(false)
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
          <h1 className="text-3xl font-bold bg-gradient-to-r from-emerald-600 via-teal-600 to-cyan-600 bg-clip-text text-transparent mb-1">Wallet Overview</h1>
          <p className="text-gray-600 text-sm font-medium">View your wallet balance and transaction summary</p>
        </div>
        <Button onClick={loadWalletData} variant="outline" className="border-2 font-semibold text-sm h-9">
          <RefreshCw className="h-4 w-4 mr-2" />
          Refresh
        </Button>
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-emerald-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading wallet data...</p>
          </div>
        </div>
      ) : (
        <>
          {/* Wallet Balance Cards */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            {/* Wallet Balance */}
            <Card className="border-2 border-emerald-200 hover:shadow-lg transition-all">
              <CardContent className="pt-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-xs text-gray-600 font-medium mb-1">Wallet Balance</p>
                    <p className="text-2xl font-bold text-emerald-600">{formatCurrency(walletData.balance)}</p>
                    <p className="text-xs text-gray-500 mt-1">From fund requests</p>
                  </div>
                  <div className="bg-emerald-100 p-3 rounded-full">
                    <Wallet className="h-5 w-5 text-emerald-600" />
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* PayIN Amount */}
            <Card className="border-2 border-purple-200 hover:shadow-lg transition-all">
              <CardContent className="pt-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-xs text-gray-600 font-medium mb-1">Net PayIN Amount</p>
                    <p className="text-2xl font-bold text-purple-600">{formatCurrency(walletData.payinAmount)}</p>
                    <p className="text-xs text-gray-500 mt-1">After charges</p>
                  </div>
                  <div className="bg-purple-100 p-3 rounded-full">
                    <TrendingUp className="h-5 w-5 text-purple-600" />
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Total Credits */}
            <Card className="border-2 border-blue-200 hover:shadow-lg transition-all">
              <CardContent className="pt-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-xs text-gray-600 font-medium mb-1">Total Credits</p>
                    <p className="text-2xl font-bold text-blue-600">{formatCurrency(walletData.totalCredit)}</p>
                    <p className="text-xs text-gray-500 mt-1">Wallet credits</p>
                  </div>
                  <div className="bg-blue-100 p-3 rounded-full">
                    <TrendingUp className="h-5 w-5 text-blue-600" />
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Total Debits */}
            <Card className="border-2 border-orange-200 hover:shadow-lg transition-all">
              <CardContent className="pt-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-xs text-gray-600 font-medium mb-1">Total Debits</p>
                    <p className="text-2xl font-bold text-orange-600">{formatCurrency(walletData.totalDebit)}</p>
                    <p className="text-xs text-gray-500 mt-1">Settlements</p>
                  </div>
                  <div className="bg-orange-100 p-3 rounded-full">
                    <TrendingDown className="h-5 w-5 text-orange-600" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Summary Card */}
          <Card className="border-2 border-gray-200 shadow-lg">
            <CardHeader className="border-b border-gray-100">
              <CardTitle className="text-lg font-bold text-gray-800" style={{ fontFamily: 'Inter, sans-serif' }}>Wallet Summary</CardTitle>
            </CardHeader>
            <CardContent className="pt-5">
              <div className="space-y-4">
                <div className="flex items-center justify-between p-4 bg-gradient-to-r from-purple-50 to-purple-100 rounded-xl border-2 border-purple-200 hover:border-purple-300 transition-colors">
                  <div className="flex items-center gap-3">
                    <div className="p-2.5 bg-purple-100 rounded-xl">
                      <TrendingUp className="h-5 w-5 text-purple-600" />
                    </div>
                    <div>
                      <p className="text-sm text-gray-700 font-medium" style={{ fontFamily: 'Inter, sans-serif' }}>Net PayIN Amount (After Charges)</p>
                      <p className="text-lg font-bold text-gray-900" style={{ fontFamily: 'Inter, sans-serif' }}>{formatCurrency(walletData.payinAmount)}</p>
                      <p className="text-xs text-gray-600 mt-1" style={{ fontFamily: 'Inter, sans-serif' }}>
                        Gross: {formatCurrency(walletData.grossPayin)} - Charges: {formatCurrency(walletData.payinCharges)}
                      </p>
                    </div>
                  </div>
                </div>

                <div className="flex items-center justify-between p-4 bg-gradient-to-r from-blue-50 to-blue-100 rounded-xl border-2 border-blue-200 hover:border-blue-300 transition-colors">
                  <div className="flex items-center gap-3">
                    <div className="p-2.5 bg-blue-100 rounded-xl">
                      <TrendingUp className="h-5 w-5 text-blue-600" />
                    </div>
                    <div>
                      <p className="text-sm text-gray-700 font-medium" style={{ fontFamily: 'Inter, sans-serif' }}>Total Wallet Credits</p>
                      <p className="text-lg font-bold text-gray-900" style={{ fontFamily: 'Inter, sans-serif' }}>{formatCurrency(walletData.totalCredit)}</p>
                    </div>
                  </div>
                </div>

                <div className="flex items-center justify-between p-4 bg-gradient-to-r from-orange-50 to-orange-100 rounded-xl border-2 border-orange-200 hover:border-orange-300 transition-colors">
                  <div className="flex items-center gap-3">
                    <div className="p-2.5 bg-orange-100 rounded-xl">
                      <TrendingDown className="h-5 w-5 text-orange-600" />
                    </div>
                    <div>
                      <p className="text-sm text-gray-700 font-medium" style={{ fontFamily: 'Inter, sans-serif' }}>Total Wallet Debits (Settlements)</p>
                      <p className="text-lg font-bold text-gray-900" style={{ fontFamily: 'Inter, sans-serif' }}>{formatCurrency(walletData.totalDebit)}</p>
                    </div>
                  </div>
                </div>

                <div className="flex items-center justify-between p-4 bg-gradient-to-r from-emerald-100 to-teal-100 rounded-xl border-2 border-emerald-300 hover:border-emerald-400 transition-colors">
                  <div className="flex items-center gap-3">
                    <div className="p-2.5 bg-white rounded-xl shadow-sm">
                      <Wallet className="h-5 w-5 text-emerald-600" />
                    </div>
                    <div>
                      <p className="text-sm text-gray-700 font-semibold" style={{ fontFamily: 'Inter, sans-serif' }}>Current Wallet Balance</p>
                      <p className="text-2xl font-bold text-emerald-700" style={{ fontFamily: 'Inter, sans-serif' }}>{formatCurrency(walletData.balance)}</p>
                      <p className="text-xs text-gray-600 mt-1" style={{ fontFamily: 'Inter, sans-serif' }}>Topped up by admin from fund requests</p>
                    </div>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </>
      )}
    </div>
  )
}
