import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Badge } from '../../components/ui/badge';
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
import { 
  Download, RefreshCw, Eye, Filter, 
  TrendingUp, DollarSign, Users, Calendar,
  ArrowUpDown, BarChart3
} from 'lucide-react';

export default function ApiLedger() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [apis, setApis] = useState([]);
  const [selectedApi, setSelectedApi] = useState('');
  const [serviceType, setServiceType] = useState('PAYIN');
  const [period, setPeriod] = useState('today');
  const [fromDate, setFromDate] = useState('');
  const [toDate, setToDate] = useState('');
  const [apiStats, setApiStats] = useState(null);
  const [merchantStats, setMerchantStats] = useState([]);
  const [dateStats, setDateStats] = useState([]);
  const [showMerchantStats, setShowMerchantStats] = useState(false);
  const [showDateStats, setShowDateStats] = useState(false);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    fetchApis();
  }, [serviceType]);

  useEffect(() => {
    if (selectedApi) {
      fetchApiStats();
    }
  }, [selectedApi, serviceType, period, fromDate, toDate]);

  const fetchApis = async () => {
    try {
      setLoading(true);
      
      if (!adminAPI.isAuthenticated()) {
        toast.error('Please login to continue');
        navigate('/login', { replace: true });
        return;
      }

      const response = await adminAPI.getApiLedgerApis(serviceType);
      
      if (response.success) {
        setApis(response.apis || []);
        // Reset selected API when service type changes
        setSelectedApi('');
        setApiStats(null);
        setMerchantStats([]);
        setDateStats([]);
        setShowMerchantStats(false);
        setShowDateStats(false);
      } else {
        toast.error(response.message || 'Failed to load APIs');
      }
    } catch (error) {
      console.error('Fetch APIs error:', error);
      
      if (error.message && (error.message.includes('token') || error.message.includes('401') || error.message.includes('Session expired'))) {
        toast.error('Session expired. Please login again.');
        navigate('/login', { replace: true });
      } else {
        toast.error(error.message || 'Failed to load APIs');
      }
    } finally {
      setLoading(false);
    }
  };

  const fetchApiStats = async () => {
    try {
      setRefreshing(true);
      
      const params = {
        api_name: selectedApi,
        service_type: serviceType,
        period: period
      };

      if (fromDate && toDate) {
        params.from_date = fromDate;
        params.to_date = toDate;
      }

      const response = await adminAPI.getApiLedgerStats(params);
      
      if (response.success) {
        setApiStats(response.stats);
      } else {
        toast.error(response.message || 'Failed to load API statistics');
      }
    } catch (error) {
      console.error('Fetch API stats error:', error);
      toast.error(error.message || 'Failed to load API statistics');
    } finally {
      setRefreshing(false);
    }
  };

  const fetchMerchantStats = async () => {
    try {
      const params = {
        api_name: selectedApi,
        service_type: serviceType,
        period: period
      };

      if (fromDate && toDate) {
        params.from_date = fromDate;
        params.to_date = toDate;
      }

      const response = await adminAPI.getApiLedgerMerchantStats(params);
      
      if (response.success) {
        setMerchantStats(response.merchant_stats || []);
        setShowMerchantStats(true);
        setShowDateStats(false);
      } else {
        toast.error(response.message || 'Failed to load merchant statistics');
      }
    } catch (error) {
      console.error('Fetch merchant stats error:', error);
      toast.error(error.message || 'Failed to load merchant statistics');
    }
  };

  const fetchDateStats = async () => {
    try {
      if (!fromDate || !toDate) {
        toast.error('Please select date range for date-wise analysis');
        return;
      }

      const params = {
        api_name: selectedApi,
        service_type: serviceType,
        from_date: fromDate,
        to_date: toDate
      };

      const response = await adminAPI.getApiLedgerDateStats(params);
      
      if (response.success) {
        setDateStats(response.date_stats || []);
        setShowDateStats(true);
        setShowMerchantStats(false);
      } else {
        toast.error(response.message || 'Failed to load date-wise statistics');
      }
    } catch (error) {
      console.error('Fetch date stats error:', error);
      toast.error(error.message || 'Failed to load date-wise statistics');
    }
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      minimumFractionDigits: 2,
    }).format(amount);
  };

  const calculateSuccessRate = (successCount, totalCount) => {
    if (totalCount === 0) return '0.00';
    return ((successCount / totalCount) * 100).toFixed(2);
  };

  const exportMerchantStats = () => {
    if (merchantStats.length === 0) return;

    const headers = [
      'Merchant ID',
      'Merchant Name',
      'Total Transactions',
      'Success Count',
      'Success Rate (%)',
      'Total Amount',
      'Total Charges',
      'Net Amount'
    ];

    const csvContent = [
      headers.join(','),
      ...merchantStats.map(stat => [
        stat.merchant_id,
        `"${stat.merchant_name}"`,
        stat.total_transactions,
        stat.success_count,
        calculateSuccessRate(stat.success_count, stat.total_transactions),
        stat.total_amount,
        stat.total_charges,
        stat.total_net_amount
      ].join(','))
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `merchant_stats_${selectedApi}_${new Date().toISOString().split('T')[0]}.csv`;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
  };

  const exportDateStats = () => {
    if (dateStats.length === 0) return;

    const headers = [
      'Date',
      'Total Transactions',
      'Success Count',
      'Success Rate (%)',
      'Total Amount',
      'Total Charges',
      'Net Amount'
    ];

    const csvContent = [
      headers.join(','),
      ...dateStats.map(stat => [
        stat.date,
        stat.total_transactions,
        stat.success_count,
        calculateSuccessRate(stat.success_count, stat.total_transactions),
        stat.total_amount,
        stat.total_charges,
        stat.total_net_amount
      ].join(','))
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `date_stats_${selectedApi}_${new Date().toISOString().split('T')[0]}.csv`;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <RefreshCw className="h-8 w-8 animate-spin" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">API Ledger</h1>
          <p className="text-muted-foreground">
            Comprehensive API-wise transaction analytics and reporting
          </p>
        </div>
        <Button
          onClick={fetchApis}
          disabled={refreshing}
          variant="outline"
        >
          <RefreshCw className={`h-4 w-4 mr-2 ${refreshing ? 'animate-spin' : ''}`} />
          Refresh
        </Button>
      </div>

      {/* Filters */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Filter className="h-5 w-5" />
            Filters
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {/* Service Type */}
            <div className="space-y-2">
              <label className="text-sm font-medium">Service Type</label>
              <select
                value={serviceType}
                onChange={(e) => setServiceType(e.target.value)}
                className="flex h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-sm shadow-sm"
              >
                <option value="PAYIN">PayIn</option>
                <option value="PAYOUT">Payout</option>
              </select>
            </div>

            {/* API Selection */}
            <div className="space-y-2">
              <label className="text-sm font-medium">API</label>
              <select
                value={selectedApi}
                onChange={(e) => setSelectedApi(e.target.value)}
                className="flex h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-sm shadow-sm"
              >
                <option value="">Select API</option>
                {apis.map((api) => (
                  <option key={api.id} value={api.id}>
                    {api.name}
                  </option>
                ))}
              </select>
            </div>

            {/* Period */}
            <div className="space-y-2">
              <label className="text-sm font-medium">Period</label>
              <select
                value={period}
                onChange={(e) => setPeriod(e.target.value)}
                className="flex h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-sm shadow-sm"
              >
                <option value="today">Today</option>
                <option value="yesterday">Yesterday</option>
                <option value="last_7_days">Last 7 Days</option>
                <option value="last_30_days">Last 30 Days</option>
              </select>
            </div>

            {/* Custom Date Range */}
            <div className="space-y-2">
              <label className="text-sm font-medium">Custom Date Range</label>
              <div className="flex gap-2">
                <Input
                  type="date"
                  value={fromDate}
                  onChange={(e) => setFromDate(e.target.value)}
                  placeholder="From"
                />
                <Input
                  type="date"
                  value={toDate}
                  onChange={(e) => setToDate(e.target.value)}
                  placeholder="To"
                />
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* API Statistics */}
      {selectedApi && apiStats && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">Total Transactions</p>
                  <p className="text-2xl font-bold">{apiStats.total_transactions}</p>
                </div>
                <ArrowUpDown className="h-8 w-8 text-muted-foreground" />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">Success Count</p>
                  <p className="text-2xl font-bold text-green-600">{apiStats.success_count}</p>
                </div>
                <TrendingUp className="h-8 w-8 text-green-600" />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">
                    Total Amount {serviceType === 'PAYIN' ? '(Without Charges)' : '(With Charges)'}
                  </p>
                  <p className="text-2xl font-bold">{formatCurrency(apiStats.total_amount)}</p>
                </div>
                <DollarSign className="h-8 w-8 text-blue-600" />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">
                    Net Amount {serviceType === 'PAYIN' ? '(After Deducting Charges)' : '(After Adding Charges)'}
                  </p>
                  <p className="text-2xl font-bold text-purple-600">{formatCurrency(apiStats.total_net_amount)}</p>
                </div>
                <BarChart3 className="h-8 w-8 text-purple-600" />
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Action Buttons */}
      {selectedApi && apiStats && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Eye className="h-5 w-5" />
              Detailed Analysis
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex gap-4">
              <Button onClick={fetchMerchantStats} variant="outline">
                <Users className="h-4 w-4 mr-2" />
                Merchant-wise Analysis
              </Button>
              <Button onClick={fetchDateStats} variant="outline">
                <Calendar className="h-4 w-4 mr-2" />
                Date-wise Analysis
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Merchant-wise Statistics */}
      {showMerchantStats && merchantStats.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span className="flex items-center gap-2">
                <Users className="h-5 w-5" />
                Merchant-wise Statistics - {selectedApi}
              </span>
              <Button onClick={exportMerchantStats} size="sm" variant="outline">
                <Download className="h-4 w-4 mr-2" />
                Export CSV
              </Button>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Merchant ID</TableHead>
                    <TableHead>Merchant Name</TableHead>
                    <TableHead>Total Transactions</TableHead>
                    <TableHead>Success Count</TableHead>
                    <TableHead>Success Rate</TableHead>
                    <TableHead>Total Amount</TableHead>
                    <TableHead>Total Charges</TableHead>
                    <TableHead>Net Amount</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {merchantStats.map((stat, index) => (
                    <TableRow key={index}>
                      <TableCell className="font-medium">{stat.merchant_id}</TableCell>
                      <TableCell>{stat.merchant_name}</TableCell>
                      <TableCell>{stat.total_transactions}</TableCell>
                      <TableCell>
                        <Badge variant="outline" className="text-green-600">
                          {stat.success_count}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        <Badge variant="secondary">
                          {calculateSuccessRate(stat.success_count, stat.total_transactions)}%
                        </Badge>
                      </TableCell>
                      <TableCell>{formatCurrency(stat.total_amount)}</TableCell>
                      <TableCell>{formatCurrency(stat.total_charges)}</TableCell>
                      <TableCell className="font-semibold">
                        {formatCurrency(stat.total_net_amount)}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Date-wise Statistics */}
      {showDateStats && dateStats.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span className="flex items-center gap-2">
                <Calendar className="h-5 w-5" />
                Date-wise Statistics - {selectedApi}
              </span>
              <Button onClick={exportDateStats} size="sm" variant="outline">
                <Download className="h-4 w-4 mr-2" />
                Export CSV
              </Button>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Date</TableHead>
                    <TableHead>Total Transactions</TableHead>
                    <TableHead>Success Count</TableHead>
                    <TableHead>Success Rate</TableHead>
                    <TableHead>Total Amount</TableHead>
                    <TableHead>Total Charges</TableHead>
                    <TableHead>Net Amount</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {dateStats.map((stat, index) => (
                    <TableRow key={index}>
                      <TableCell className="font-medium">{stat.date}</TableCell>
                      <TableCell>{stat.total_transactions}</TableCell>
                      <TableCell>
                        <Badge variant="outline" className="text-green-600">
                          {stat.success_count}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        <Badge variant="secondary">
                          {calculateSuccessRate(stat.success_count, stat.total_transactions)}%
                        </Badge>
                      </TableCell>
                      <TableCell>{formatCurrency(stat.total_amount)}</TableCell>
                      <TableCell>{formatCurrency(stat.total_charges)}</TableCell>
                      <TableCell className="font-semibold">
                        {formatCurrency(stat.total_net_amount)}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}