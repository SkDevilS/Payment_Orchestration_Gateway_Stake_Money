import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { 
  TrendingUp, TrendingDown, DollarSign, 
  ArrowUpCircle, ArrowDownCircle, Clock, RefreshCw 
} from 'lucide-react'
import { formatCurrency } from '@/lib/utils'
import adminAPI from '@/api/admin_api'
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
  const [lastUpdated, setLastUpdated] = useState(null)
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
  const [totals, setTotals] = useState({
    totalPayinCharges: 0,
    totalPayoutCharges: 0,
    totalIncome: 0,
    totalSettled: 0,
    totalUnsettled: 0
  })

  useEffect(() => {
    loadDashboardData()
    
    // Auto-refresh every 30 seconds
    const intervalId = setInterval(() => {
      loadDashboardData()
    }, 30000) // 30 seconds
    
    // Cleanup interval on component unmount
    return () => clearInterval(intervalId)
  }, [])

  const loadDashboardData = async () => {
    try {
      setLoading(true)
      const [payinResponse, payoutResponse, walletSummaryResponse] = await Promise.all([
        adminAPI.getPayinStats(),
        adminAPI.getPayoutStats(),
        adminAPI.getWalletSummary()
      ])
      
      if (payinResponse.success) {
        setPayinStats(payinResponse.stats)
        
        // Update totals with payin charges
        if (payinResponse.totals) {
          setTotals(prev => ({
            ...prev,
            totalPayinCharges: payinResponse.totals.total_payin_charges
          }))
        }
        
        // Update time range data with payin data
        if (payinResponse.timeRanges) {
          setTimeRangeData(prev => ({
            today: { ...prev.today, payin: payinResponse.timeRanges.today.payin },
            yesterday: { ...prev.yesterday, payin: payinResponse.timeRanges.yesterday.payin },
            last7days: { ...prev.last7days, payin: payinResponse.timeRanges.last7days.payin },
            last30days: { ...prev.last30days, payin: payinResponse.timeRanges.last30days.payin },
          }))
        }
      }
      
      if (payoutResponse.success) {
        setPayoutStats(payoutResponse.stats)
        
        // Update totals with payout charges
        if (payoutResponse.totals) {
          setTotals(prev => ({
            ...prev,
            totalPayoutCharges: payoutResponse.totals.total_payout_charges,
            totalIncome: prev.totalPayinCharges + payoutResponse.totals.total_payout_charges
          }))
        }
        
        // Update time range data with payout data
        if (payoutResponse.timeRanges) {
          setTimeRangeData(prev => ({
            today: { ...prev.today, payout: payoutResponse.timeRanges.today.payout },
            yesterday: { ...prev.yesterday, payout: payoutResponse.timeRanges.yesterday.payout },
            last7days: { ...prev.last7days, payout: payoutResponse.timeRanges.last7days.payout },
            last30days: { ...prev.last30days, payout: payoutResponse.timeRanges.last30days.payout },
          }))
        }
      }
      
      if (walletSummaryResponse.success && walletSummaryResponse.data) {
        setTotals(prev => ({
          ...prev,
          totalSettled: walletSummaryResponse.data.total_settled || 0,
          totalUnsettled: walletSummaryResponse.data.total_unsettled || 0
        }))
      }
      
      setLastUpdated(new Date())
    } catch (error) {
      toast.error('Failed to load dashboard data')
      console.error('Dashboard data error:', error)
    } finally {
      setLoading(false)
    }
  }

  const stats = {
    settled: payinStats.success.amount,
    unsettled: payinStats.pending.amount,
    total: payinStats.success.amount + payinStats.pending.amount + payinStats.failed.amount,
  }

  const payoutTotals = {
    total: payoutStats.success.amount + payoutStats.pending.amount + payoutStats.queued.amount + payoutStats.failed.amount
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
          <h1 className="text-3xl font-bold bg-gradient-to-r from-purple-600 via-indigo-600 to-blue-600 bg-clip-text text-transparent mb-1">
            Dashboard Overview
          </h1>
          <p className="text-gray-600 text-sm font-medium">Monitor your payment operations in real-time</p>
          {lastUpdated && (
            <p className="text-xs text-gray-500 mt-1.5 flex items-center gap-2">
              <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span>
              Last updated: {lastUpdated.toLocaleTimeString()} • Auto-refresh: 30s
            </p>
          )}
        </div>
        <Button 
          onClick={loadDashboardData} 
          className="bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 text-white shadow-lg hover:shadow-xl transition-all duration-300 font-semibold text-sm px-5"
        >
          <RefreshCw className="h-4 w-4 mr-2" />
          Refresh Data
        </Button>
      </div>

      {/* Main Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <StatCard
          title="Settled Amount"
          amount={stats.settled}
          trend={12.5}
          icon={TrendingUp}
          borderColor="border-emerald-300"
          iconBg="bg-emerald-100"
          iconColor="text-emerald-600"
        />
        <StatCard
          title="Unsettled Amount"
          amount={stats.unsettled}
          trend={-3.2}
          icon={Clock}
          borderColor="border-amber-300"
          iconBg="bg-amber-100"
          iconColor="text-amber-600"
        />
        <StatCard
          title="Total Amount"
          amount={stats.total}
          trend={8.7}
          icon={DollarSign}
          borderColor="border-blue-300"
          iconBg="bg-blue-100"
          iconColor="text-blue-600"
        />
      </div>

      {/* Business Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card className="hover:shadow-xl transition-all duration-300 bg-white border-2 border-emerald-200">
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <CardTitle className="text-sm font-semibold text-gray-700">Total Successful Payin</CardTitle>
            <div className="p-2.5 bg-emerald-100 rounded-xl">
              <ArrowUpCircle className="h-5 w-5 text-emerald-600" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-emerald-700 mb-1">{formatCurrency(payinStats.success.amount)}</div>
            <p className="text-xs text-gray-600 font-medium">{payinStats.success.count} transactions</p>
          </CardContent>
        </Card>
        
        <Card className="hover:shadow-xl transition-all duration-300 bg-white border-2 border-blue-200">
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <CardTitle className="text-sm font-semibold text-gray-700">Total Payout</CardTitle>
            <div className="p-2.5 bg-blue-100 rounded-xl">
              <ArrowDownCircle className="h-5 w-5 text-blue-600" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-blue-700 mb-1">{formatCurrency(payoutStats.success.amount)}</div>
            <p className="text-xs text-gray-600 font-medium">{payoutStats.success.count} transactions</p>
          </CardContent>
        </Card>
        
        <Card className="hover:shadow-xl transition-all duration-300 bg-white border-2 border-purple-200">
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <CardTitle className="text-sm font-semibold text-gray-700">Total Income</CardTitle>
            <div className="p-2.5 bg-purple-100 rounded-xl">
              <DollarSign className="h-5 w-5 text-purple-600" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-purple-700 mb-1">{formatCurrency(totals.totalIncome)}</div>
            <p className="text-xs text-gray-600 font-medium">
              Payin: {formatCurrency(totals.totalPayinCharges)} + Payout: {formatCurrency(totals.totalPayoutCharges)}
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Time Range Stats - First */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <TimeRangeStats title="Today" data={timeRangeData.today} />
        <TimeRangeStats title="Yesterday" data={timeRangeData.yesterday} />
        <TimeRangeStats title="Last 7 Days" data={timeRangeData.last7days} />
        <TimeRangeStats title="Last 30 Days" data={timeRangeData.last30days} />
      </div>

      {/* Wallet Summary - Settled and Unsettled */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card className="border-2 border-green-200 bg-gradient-to-br from-green-50 to-white">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-gray-600 flex items-center gap-2">
              <TrendingUp className="h-4 w-4 text-green-600" />
              Total Settled Amount (All Merchants)
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold text-green-700">
              {formatCurrency(totals.totalSettled)}
            </p>
            <p className="text-xs text-gray-500 mt-2">Available for merchant payouts</p>
          </CardContent>
        </Card>

        <Card className="border-2 border-orange-200 bg-gradient-to-br from-orange-50 to-white">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-gray-600 flex items-center gap-2">
              <Clock className="h-4 w-4 text-orange-600" />
              Total Unsettled Amount (All Merchants)
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold text-orange-700">
              {formatCurrency(totals.totalUnsettled)}
            </p>
            <p className="text-xs text-gray-500 mt-2">Pending admin settlement approval</p>
          </CardContent>
        </Card>
      </div>

      {/* Payin/Payout Tabs - Second */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <Tabs defaultValue="payin" className="w-full">
          <TabsList className="grid w-full max-w-md grid-cols-2 mb-6">
            <TabsTrigger value="payin" className="data-[state=active]:bg-emerald-600 data-[state=active]:text-white font-semibold" style={{ fontFamily: 'Inter, sans-serif' }}>
              Payin Transactions
            </TabsTrigger>
            <TabsTrigger value="payout" className="data-[state=active]:bg-blue-600 data-[state=active]:text-white font-semibold" style={{ fontFamily: 'Inter, sans-serif' }}>
              Payout Transactions
            </TabsTrigger>
          </TabsList>
          
          <TabsContent value="payin" className="space-y-0 mt-0">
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

          <TabsContent value="payout" className="space-y-0 mt-0">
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
