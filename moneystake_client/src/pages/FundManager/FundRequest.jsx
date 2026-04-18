import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Badge } from '@/components/ui/badge'
import { FileText, RefreshCw } from 'lucide-react'
import { toast } from 'sonner'
import { clientAPI } from '@/api/client_api'
import { formatCurrency, formatDateTime } from '@/lib/utils'

export default function FundRequest() {
  const [amount, setAmount] = useState('')
  const [remarks, setRemarks] = useState('')
  const [requests, setRequests] = useState([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    fetchRequests()
  }, [])

  const fetchRequests = async () => {
    try {
      const response = await clientAPI.getFundRequests()
      if (response.success) {
        setRequests(response.data)
      }
    } catch (error) {
      console.error('Error fetching requests:', error)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (!amount || parseFloat(amount) <= 0) {
      toast.error('Please enter a valid amount')
      return
    }
    
    setLoading(true)
    
    try {
      const response = await clientAPI.createFundRequest({
        amount: parseFloat(amount),
        remarks: remarks
      })
      
      if (response.success) {
        toast.success('Fund request submitted successfully!')
        setAmount('')
        setRemarks('')
        fetchRequests()
      } else {
        toast.error(response.message || 'Request failed')
      }
    } catch (error) {
      toast.error(error.message || 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setAmount('')
    setRemarks('')
    toast.info('Form reset')
  }

  const getStatusBadge = (status) => {
    const statusColors = {
      'PENDING': 'bg-yellow-100 text-yellow-700',
      'APPROVED': 'bg-green-100 text-green-700',
      'REJECTED': 'bg-red-100 text-red-700'
    }
    
    return (
      <Badge className={`${statusColors[status]} hover:${statusColors[status]}`}>
        {status}
      </Badge>
    )
  }

  return (
    <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div>
        <h1 className="text-3xl font-bold bg-gradient-to-r from-indigo-600 via-purple-600 to-indigo-700 bg-clip-text text-transparent mb-1">
          Fund Request
        </h1>
        <p className="text-gray-600 text-sm font-medium">Request funds from admin to top up your wallet</p>
      </div>

      <Card className="border-2 border-indigo-100 shadow-lg">
        <CardHeader className="bg-gradient-to-r from-indigo-50 to-purple-50 border-b-2 border-indigo-100">
          <CardTitle className="flex items-center gap-2 text-indigo-900">
            <FileText className="h-5 w-5" />
            Submit Fund Request
          </CardTitle>
        </CardHeader>
        <CardContent className="pt-6">
          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-2">
                <Label className="text-sm font-semibold text-gray-700">Amount *</Label>
                <Input
                  type="number"
                  placeholder="0.00"
                  value={amount}
                  onChange={(e) => setAmount(e.target.value)}
                  className="h-11 text-sm border-2 focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                  required
                  min="1"
                  step="0.01"
                />
              </div>

              <div className="space-y-2">
                <Label className="text-sm font-semibold text-gray-700">Remarks (Optional)</Label>
                <Input
                  type="text"
                  placeholder="Enter remarks"
                  value={remarks}
                  onChange={(e) => setRemarks(e.target.value)}
                  className="h-11 text-sm border-2 focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                />
              </div>
            </div>

            <div className="flex gap-3">
              <Button
                type="submit"
                disabled={loading}
                className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white px-8 h-11 shadow-md hover:shadow-lg transition-all font-semibold"
              >
                {loading ? 'Submitting...' : 'Submit Request'}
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

      <Card className="border-2 border-indigo-100 shadow-lg">
        <CardHeader className="bg-gradient-to-r from-indigo-50 to-purple-50 border-b-2 border-indigo-100">
          <div className="flex items-center justify-between">
            <CardTitle className="text-lg font-bold text-indigo-900">Request History</CardTitle>
            <Button
              variant="ghost"
              size="sm"
              onClick={fetchRequests}
              className="text-indigo-600 hover:text-indigo-900 hover:bg-indigo-100"
            >
              <RefreshCw className="h-4 w-4" />
            </Button>
          </div>
        </CardHeader>
        <CardContent className="p-0">
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow className="bg-gray-50">
                  <TableHead className="font-bold text-xs">REQUEST ID</TableHead>
                  <TableHead className="font-bold text-xs">AMOUNT</TableHead>
                  <TableHead className="font-bold text-xs">STATUS</TableHead>
                  <TableHead className="font-bold text-xs">REQUESTED AT</TableHead>
                  <TableHead className="font-bold text-xs">PROCESSED AT</TableHead>
                  <TableHead className="font-bold text-xs">REMARKS</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {requests.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={6} className="text-center py-12 text-gray-500">
                      <div className="flex flex-col items-center gap-2">
                        <FileText className="h-12 w-12 text-gray-300" />
                        <p className="font-medium">No requests found</p>
                      </div>
                    </TableCell>
                  </TableRow>
                ) : (
                  requests.map((request) => (
                    <TableRow key={request.id} className="hover:bg-indigo-50 transition-colors">
                      <TableCell className="font-mono text-xs font-medium">{request.request_id}</TableCell>
                      <TableCell className="font-semibold text-sm">{formatCurrency(request.amount)}</TableCell>
                      <TableCell>{getStatusBadge(request.status)}</TableCell>
                      <TableCell className="text-sm whitespace-nowrap">{formatDateTime(request.requested_at)}</TableCell>
                      <TableCell className="text-sm whitespace-nowrap">
                        {request.processed_at ? formatDateTime(request.processed_at) : '-'}
                      </TableCell>
                      <TableCell className="text-sm">{request.remarks || '-'}</TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
