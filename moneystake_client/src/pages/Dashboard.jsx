import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { 
  TrendingUp, DollarSign, 
  ArrowUpCircle, ArrowDownCircle, Clock, RefreshCw, Wallet 
} from 'lucide-react'
import { formatCurrency } from '@/lib/utils'
import clientAPI from '@/api/client_api'
import { toast } from 'sonner'

const StatCard = ({ title, amount, trend, icon: Icon, borderColor, iconBg, iconColor }) => (
  <Card className={`hover:shadow-xl transition-all duration-300 hover:-translate-y-1 bg-white border-2 ${borderColor}`}>
    <CardHeader className="flex flex-row items-center justify-between pb-2">
      <CardTitle className="text-xs font-semibold text-gray-700 tracking-wide" style={{ fontFamily: 'Inter, sans-serif' }}>
        {title}
      </CardTitle>
      <div className={`p-2 ${iconBg} rounded-lg`}>
        <Icon className={`h-4 w-4 ${iconColor}`} />
      </div>
    </CardHeader>
    <CardContent>
      <div className="text-2xl font-bold text-gray-900 mb-1.5" style={{ fontFamily: 'Inter, sans-serif' }}>
        {formatCurrency(amount)}
      </div>
      {trend && (
        <div className="flex items-center gap-1 text-gray-600">
          <span className={`text-xs font-medium px-1.5 py-0.5 rounded-full ${trend > 0 ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`} style={{ fontFamily: 'Inter, sans-serif' }}>
            {trend > 0 ? '↑' : '↓'} {Math.abs(trend)}%
          </span>
          <span className="text-xs" style={{ fontFamily: 'Inter, sans-serif' }}>from yesterday</span>
        </div>
      )}
    </CardContent>
  </Card>
)

const TimeRangeStats = ({ title, data }) => (
  <Card className="hover:shadow-lg transition-all duration-300 bg-white border border-gray-200">
    <CardHeader className="pb-2 border-b border-gray-100">
      <CardTitle className="text-sm font-bold text-gray-800" style={{ fontFamily: 'Inter, sans-serif' }}>
        {title}
      </CardTitle>
    </CardHeader>
    <CardContent className="pt-3">
      <div className="space-y-2">
        <div className="flex items-center justify-between p-2 bg-white rounded-lg border-2 border-emerald-200 hover:border-emerald-300 transition-colors">
          <span className="text-xs font-semibold text-gray-700" style={{ fontFamily: 'Inter, sans-serif' }}>Payin</span>
          <span className="text-base font-bold text-emerald-600" style={{ fontFamily: 'Inter, sans-serif' }}>{formatCurrency(data.payin)}</span>
        </div>
        <div className="flex items-center justify-between p-2 bg-white rounded-lg border-2 border-blue-200 hover:border-blue-300 transition-colors">
          <span className="text-xs font-semibold text-gray-700" style={{ fontFamily: 'Inter, sans-serif' }}>Payout</span>
          <span className="text-base font-bold text-blue-600" style={{ fontFamily: 'Inter, sans-serif' }}>{formatCurrency(data.payout)}</span>
        </div>
      </div>
    </CardContent>
  </Card>
)

export default function Dashboard() {
  const [loading, setLoading] = useState(true)
  const [walletData, setWalletData] = useState({
    balance: 0,
    netPayin: 0,
    grossPayin: 0,
    payinCharges: 0,
    totalPayout: 0,
    settled_balance: 0,
    unsettled_balance: 0
  })
  const [payinStats, setPayinStats] = useState({
    success: { count: 0, amount: 0 },
    pending: { count: 0, amount: 0 },
    failed: { count: 0, amount: 0 }
  })
  const [payoutStats, setPayoutStats] = useState({
    success: { count: 0, amount: 0 },
    pending: { count: 0, amount: 0 },
    failed: { count: 0, amount: 0 },
    queued: { count: 0, amount: 0 }
  })
  const [timeRangeData, setTimeRangeData] = useState({
    today: { payin: 0, payout: 0 },
    yesterday: { payin: 0, payout: 0 },
    last7days: { payin: 0, payout: 0 },
    last30days: { payin: 0, payout: 0 },
  })

  useEffect(() => {
    loadDashboardData()
  }, [])

  const loadDashboardData = async () => {
    try {
      setLoading(true)
      
      // Fetch wallet data, payin stats, and payout stats with individual error handling
      const [walletResponse, payinStatsResponse, payoutStatsResponse] = await Promise.allSettled([
        clientAPI.getWalletOverview().catch(err => {
          console.error('Wallet overview error:', err)
          return { success: false, error: err.message }
        }),
        clientAPI.getPayinStats().catch(err => {
          console.error('Payin stats error:', err)
          return { success: false, error: err.message }
        }),
        clientAPI.getPayoutStats().catch(err => {
          console.error('Payout stats error:', err)
          return { success: false, error: err.message }
        })
      ])
      
      // Handle wallet data
      if (walletResponse.status === 'fulfilled' && walletResponse.value.success && walletResponse.value.data) {
        setWalletData({
          balance: walletResponse.value.data.balance || 0,
          netPayin: walletResponse.value.data.payin_amount || 0,  // Net PayIN (after charges)
          grossPayin: walletResponse.value.data.gross_payin || 0,  // Gross PayIN (before charges)
          payinCharges: walletResponse.value.data.payin_charges || 0,  // Total charges
          totalPayout: walletResponse.value.data.total_settlements || 0,
          settled_balance: walletResponse.value.data.settled_balance || 0,  // Settled amount
          unsettled_balance: walletResponse.value.data.unsettled_balance || 0  // Unsettled amount
        })
      } else {
        console.warn('Wallet data not available')
      }
      
      // Handle payin stats
      if (payinStatsResponse.status === 'fulfilled' && payinStatsResponse.value.success) {
        setPayinStats(payinStatsResponse.value.stats || {
          success: { count: 0, amount: 0 },
          pending: { count: 0, amount: 0 },
          failed: { count: 0, amount: 0 }
        })
        
        // Update time range data with payin data
        if (payinStatsResponse.value.timeRanges) {
          setTimeRangeData(prev => ({
            today: { ...prev.today, payin: payinStatsResponse.value.timeRanges.today.payin },
            yesterday: { ...prev.yesterday, payin: payinStatsResponse.value.timeRanges.yesterday.payin },
            last7days: { ...prev.last7days, payin: payinStatsResponse.value.timeRanges.last7days.payin },
            last30days: { ...prev.last30days, payin: payinStatsResponse.value.timeRanges.last30days.payin },
          }))
        }
      } else {
        console.warn('Payin stats not available')
      }
      
      // Handle payout stats
      if (payoutStatsResponse.status === 'fulfilled' && payoutStatsResponse.value.success) {
        setPayoutStats(payoutStatsResponse.value.stats || {
          success: { count: 0, amount: 0 },
          pending: { count: 0, amount: 0 },
          failed: { count: 0, amount: 0 },
          queued: { count: 0, amount: 0 }
        })
        
        // Update time range data with payout data
        if (payoutStatsResponse.value.timeRanges) {
          setTimeRangeData(prev => ({
            today: { ...prev.today, payout: payoutStatsResponse.value.timeRanges.today.payout },
            yesterday: { ...prev.yesterday, payout: payoutStatsResponse.value.timeRanges.yesterday.payout },
            last7days: { ...prev.last7days, payout: payoutStatsResponse.value.timeRanges.last7days.payout },
            last30days: { ...prev.last30days, payout: payoutStatsResponse.value.timeRanges.last30days.payout },
          }))
        }
      } else {
        console.warn('Payout stats not available')
      }
      
      // Check if all requests failed
      const allFailed = 
        (walletResponse.status === 'rejected' || !walletResponse.value?.success) &&
        (payinStatsResponse.status === 'rejected' || !payinStatsResponse.value?.success) &&
        (payoutStatsResponse.status === 'rejected' || !payoutStatsResponse.value?.success)
      
      if (allFailed) {
        toast.error('Failed to load dashboard data. Please check your connection.')
      }
    } catch (error) {
      toast.error('Failed to load dashboard data')
      console.error('Dashboard data error:', error)
    } finally {
      setLoading(false)
    }
  }

  const stats = {
    settled: walletData.balance,
    unsettled: payinStats.pending.amount,
    total: walletData.balance + payinStats.pending.amount,
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading dashboard...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-emerald-600 via-teal-600 to-cyan-600 bg-clip-text text-transparent mb-1">
            Dashboard Overview
          </h1>
          <p className="text-gray-600 text-sm font-medium">Track your business performance at a glance</p>
        </div>
        <Button 
          onClick={loadDashboardData} 
          className="bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700 text-white shadow-lg hover:shadow-xl transition-all duration-300 font-semibold text-sm px-5"
        >
          <RefreshCw className="h-4 w-4 mr-2" />
          Refresh Data
        </Button>
      </div>

      {/* Main Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        {/* First Box: Net PayIN with deductions */}
        <Card className="hover:shadow-xl transition-all duration-300 hover:-translate-y-1 bg-white border-2 border-emerald-300">
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <CardTitle className="text-sm font-semibold text-gray-700 tracking-wide">Net PayIN</CardTitle>
            <div className="p-2.5 bg-emerald-100 rounded-xl">
              <TrendingUp className="h-5 w-5 text-emerald-600" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-gray-900 mb-2">{formatCurrency(walletData.netPayin)}</div>
            <p className="text-xs text-gray-600 font-medium">
              Gross: {formatCurrency(walletData.grossPayin)} - Charges: {formatCurrency(walletData.payinCharges)}
            </p>
          </CardContent>
        </Card>

        {/* Second Box: Total PayIN (Gross) */}
        <Card className="hover:shadow-xl transition-all duration-300 hover:-translate-y-1 bg-white border-2 border-blue-300">
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <CardTitle className="text-sm font-semibold text-gray-700 tracking-wide">Total PayIN</CardTitle>
            <div className="p-2.5 bg-blue-100 rounded-xl">
              <DollarSign className="h-5 w-5 text-blue-600" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-gray-900 mb-2">{formatCurrency(walletData.grossPayin)}</div>
            <p className="text-xs text-gray-600 font-medium">
              Gross amount before charges
            </p>
          </CardContent>
        </Card>

        {/* Third Box: Total Payout */}
        <Card className="hover:shadow-xl transition-all duration-300 hover:-translate-y-1 bg-white border-2 border-purple-300">
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <CardTitle className="text-sm font-semibold text-gray-700 tracking-wide">Total Payout</CardTitle>
            <div className="p-2.5 bg-purple-100 rounded-xl">
              <ArrowDownCircle className="h-5 w-5 text-purple-600" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-gray-900 mb-2">{formatCurrency(walletData.totalPayout)}</div>
            <p className="text-xs text-gray-600 font-medium">
              Total settled to bank
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Wallet Balance Cards - Settled and Unsettled */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <Card className="hover:shadow-xl transition-all duration-300 hover:-translate-y-1 bg-gradient-to-br from-emerald-50 to-white border-2 border-emerald-300">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-semibold text-gray-700 tracking-wide flex items-center gap-2" style={{ fontFamily: 'Inter, sans-serif' }}>
              <Wallet className="h-4 w-4 text-emerald-600" />
              Settled Balance
            </CardTitle>
            <div className="p-2 bg-emerald-100 rounded-lg">
              <Wallet className="h-5 w-5 text-emerald-600" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-emerald-700 mb-2" style={{ fontFamily: 'Inter, sans-serif' }}>
              {formatCurrency(walletData.settled_balance)}
            </div>
            <p className="text-xs text-gray-600 font-medium" style={{ fontFamily: 'Inter, sans-serif' }}>
              Available for payout - approved by admin
            </p>
          </CardContent>
        </Card>

        <Card className="hover:shadow-xl transition-all duration-300 hover:-translate-y-1 bg-gradient-to-br from-amber-50 to-white border-2 border-amber-300">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-semibold text-gray-700 tracking-wide flex items-center gap-2" style={{ fontFamily: 'Inter, sans-serif' }}>
              <Clock className="h-4 w-4 text-amber-600" />
              Unsettled Balance
            </CardTitle>
            <div className="p-2 bg-amber-100 rounded-lg">
              <Clock className="h-5 w-5 text-amber-600" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-amber-700 mb-2" style={{ fontFamily: 'Inter, sans-serif' }}>
              {formatCurrency(walletData.unsettled_balance)}
            </div>
            <p className="text-xs text-gray-600 font-medium" style={{ fontFamily: 'Inter, sans-serif' }}>
              Pending admin settlement approval
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Time Range Stats - Always Visible */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <TimeRangeStats title="Today" data={timeRangeData.today} />
        <TimeRangeStats title="Yesterday" data={timeRangeData.yesterday} />
        <TimeRangeStats title="Last 7 Days" data={timeRangeData.last7days} />
        <TimeRangeStats title="Last 30 Days" data={timeRangeData.last30days} />
      </div>

      {/* Payin/Payout Tabs */}
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <Tabs defaultValue="payin" className="w-full">
          <TabsList className="grid w-full max-w-md grid-cols-2 mb-5">
            <TabsTrigger value="payin" className="data-[state=active]:bg-emerald-600 data-[state=active]:text-white font-semibold text-sm" style={{ fontFamily: 'Inter, sans-serif' }}>
              Payin Transactions
            </TabsTrigger>
            <TabsTrigger value="payout" className="data-[state=active]:bg-blue-600 data-[state=active]:text-white font-semibold text-sm" style={{ fontFamily: 'Inter, sans-serif' }}>
              Payout Transactions
            </TabsTrigger>
          </TabsList>
          
          <TabsContent value="payin" className="space-y-0">
            <Card className="border-2 border-gray-200">
              <CardHeader className="border-b border-gray-100">
                <CardTitle className="text-lg font-bold text-gray-800" style={{ fontFamily: 'Inter, sans-serif' }}>Transaction Status</CardTitle>
              </CardHeader>
              <CardContent className="pt-6">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="p-5 bg-white rounded-xl border-2 border-emerald-200 hover:border-emerald-300 transition-colors">
                    <div className="flex items-center justify-between mb-3">
                      <div>
                        <p className="text-sm text-gray-600 font-medium" style={{ fontFamily: 'Inter, sans-serif' }}>Success</p>
                        <p className="text-3xl font-bold text-emerald-600" style={{ fontFamily: 'Inter, sans-serif' }}>{payinStats.success.count}</p>
                      </div>
                      <div className="p-3 bg-emerald-100 rounded-xl">
                        <ArrowUpCircle className="h-8 w-8 text-emerald-600" />
                      </div>
                    </div>
                    <p className="text-sm text-gray-700 font-semibold" style={{ fontFamily: 'Inter, sans-serif' }}>{formatCurrency(payinStats.success.amount)}</p>
                  </div>
                  <div className="p-5 bg-white rounded-xl border-2 border-amber-200 hover:border-amber-300 transition-colors">
                    <div className="flex items-center justify-between mb-3">
                      <div>
                        <p className="text-sm text-gray-600 font-medium" style={{ fontFamily: 'Inter, sans-serif' }}>Pending</p>
                        <p className="text-3xl font-bold text-amber-600" style={{ fontFamily: 'Inter, sans-serif' }}>{payinStats.pending.count}</p>
                      </div>
                      <div className="p-3 bg-amber-100 rounded-xl">
                        <Clock className="h-8 w-8 text-amber-600" />
                      </div>
                    </div>
                    <p className="text-sm text-gray-700 font-semibold" style={{ fontFamily: 'Inter, sans-serif' }}>{formatCurrency(payinStats.pending.amount)}</p>
                  </div>
                  <div className="p-5 bg-white rounded-xl border-2 border-red-200 hover:border-red-300 transition-colors">
                    <div className="flex items-center justify-between mb-3">
                      <div>
                        <p className="text-sm text-gray-600 font-medium" style={{ fontFamily: 'Inter, sans-serif' }}>Failed</p>
                        <p className="text-3xl font-bold text-red-600" style={{ fontFamily: 'Inter, sans-serif' }}>{payinStats.failed.count}</p>
                      </div>
                      <div className="p-3 bg-red-100 rounded-xl">
                        <ArrowDownCircle className="h-8 w-8 text-red-600" />
                      </div>
                    </div>
                    <p className="text-sm text-gray-700 font-semibold" style={{ fontFamily: 'Inter, sans-serif' }}>{formatCurrency(payinStats.failed.amount)}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="payout" className="space-y-0">
            <Card className="border-2 border-gray-200">
              <CardHeader className="border-b border-gray-100">
                <CardTitle className="text-lg font-bold text-gray-800" style={{ fontFamily: 'Inter, sans-serif' }}>Transaction Status</CardTitle>
              </CardHeader>
              <CardContent className="pt-6">
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div className="p-5 bg-white rounded-xl border-2 border-emerald-200 hover:border-emerald-300 transition-colors">
                    <div className="flex items-center justify-between mb-3">
                      <div>
                        <p className="text-sm text-gray-600 font-medium" style={{ fontFamily: 'Inter, sans-serif' }}>Success</p>
                        <p className="text-3xl font-bold text-emerald-600" style={{ fontFamily: 'Inter, sans-serif' }}>{payoutStats.success.count}</p>
                      </div>
                      <div className="p-3 bg-emerald-100 rounded-xl">
                        <ArrowUpCircle className="h-8 w-8 text-emerald-600" />
                      </div>
                    </div>
                    <p className="text-sm text-gray-700 font-semibold" style={{ fontFamily: 'Inter, sans-serif' }}>{formatCurrency(payoutStats.success.amount)}</p>
                  </div>
                  <div className="p-5 bg-white rounded-xl border-2 border-blue-200 hover:border-blue-300 transition-colors">
                    <div className="flex items-center justify-between mb-3">
                      <div>
                        <p className="text-sm text-gray-600 font-medium" style={{ fontFamily: 'Inter, sans-serif' }}>Queued</p>
                        <p className="text-3xl font-bold text-blue-600" style={{ fontFamily: 'Inter, sans-serif' }}>{payoutStats.queued.count}</p>
                      </div>
                      <div className="p-3 bg-blue-100 rounded-xl">
                        <Clock className="h-8 w-8 text-blue-600" />
                      </div>
                    </div>
                    <p className="text-sm text-gray-700 font-semibold" style={{ fontFamily: 'Inter, sans-serif' }}>{formatCurrency(payoutStats.queued.amount)}</p>
                  </div>
                  <div className="p-5 bg-white rounded-xl border-2 border-amber-200 hover:border-amber-300 transition-colors">
                    <div className="flex items-center justify-between mb-3">
                      <div>
                        <p className="text-sm text-gray-600 font-medium" style={{ fontFamily: 'Inter, sans-serif' }}>Pending</p>
                        <p className="text-3xl font-bold text-amber-600" style={{ fontFamily: 'Inter, sans-serif' }}>{payoutStats.pending.count}</p>
                      </div>
                      <div className="p-3 bg-amber-100 rounded-xl">
                        <Clock className="h-8 w-8 text-amber-600" />
                      </div>
                    </div>
                    <p className="text-sm text-gray-700 font-semibold" style={{ fontFamily: 'Inter, sans-serif' }}>{formatCurrency(payoutStats.pending.amount)}</p>
                  </div>
                  <div className="p-5 bg-white rounded-xl border-2 border-red-200 hover:border-red-300 transition-colors">
                    <div className="flex items-center justify-between mb-3">
                      <div>
                        <p className="text-sm text-gray-600 font-medium" style={{ fontFamily: 'Inter, sans-serif' }}>Failed</p>
                        <p className="text-3xl font-bold text-red-600" style={{ fontFamily: 'Inter, sans-serif' }}>{payoutStats.failed.count}</p>
                      </div>
                      <div className="p-3 bg-red-100 rounded-xl">
                        <ArrowDownCircle className="h-8 w-8 text-red-600" />
                      </div>
                    </div>
                    <p className="text-sm text-gray-700 font-semibold" style={{ fontFamily: 'Inter, sans-serif' }}>{formatCurrency(payoutStats.failed.amount)}</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
