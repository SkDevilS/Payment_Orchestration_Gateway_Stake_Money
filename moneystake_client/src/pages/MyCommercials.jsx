import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { CreditCard, Download, RefreshCw, AlertCircle } from 'lucide-react'
import { toast } from 'sonner'
import clientAPI from '@/api/client_api'
import jsPDF from 'jspdf'
import 'jspdf-autotable'

export default function MyCommercials() {
  const [loading, setLoading] = useState(true)
  const [commercialData, setCommercialData] = useState({
    scheme: null,
    charges: {
      payout: [],
      payin: []
    }
  })

  useEffect(() => {
    loadCommercials()
  }, [])

  const loadCommercials = async () => {
    try {
      setLoading(true)
      const response = await clientAPI.getCommercials()
      if (response.success) {
        setCommercialData({
          scheme: response.scheme,
          charges: response.charges
        })
      }
    } catch (error) {
      toast.error('Failed to load commercials')
      console.error('Load commercials error:', error)
    } finally {
      setLoading(false)
    }
  }

  const formatAmount = (amount) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0
    }).format(amount)
  }

  const formatChargeValue = (value, type) => {
    if (type === 'PERCENTAGE') {
      return `${value}%`
    }
    return formatAmount(value)
  }

  const handleDownload = () => {
    if (!commercialData.scheme) {
      toast.error('No commercial data to download')
      return
    }

    try {
      const doc = new jsPDF()
      const merchantName = clientAPI.getMerchantName() || 'Merchant'
      const merchantId = clientAPI.getMerchantId() || 'N/A'
      const currentDate = new Date().toLocaleDateString('en-IN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })

      // Add header
      doc.setFontSize(20)
      doc.setTextColor(234, 88, 12) // Orange color
      doc.text('Commercial Scheme Report', 105, 20, { align: 'center' })
      
      // Add merchant info
      doc.setFontSize(10)
      doc.setTextColor(0, 0, 0)
      doc.text(`Merchant: ${merchantName}`, 14, 35)
      doc.text(`Merchant ID: ${merchantId}`, 14, 40)
      doc.text(`Scheme: ${commercialData.scheme.scheme_name}`, 14, 45)
      doc.text(`Generated: ${currentDate}`, 14, 50)
      
      // Add line separator
      doc.setDrawColor(234, 88, 12)
      doc.setLineWidth(0.5)
      doc.line(14, 55, 196, 55)

      let yPosition = 65

      // Add Payout Charges Table
      if (commercialData.charges.payout.length > 0) {
        doc.setFontSize(14)
        doc.setTextColor(234, 88, 12)
        doc.text('Payout Charges', 14, yPosition)
        yPosition += 5

        const payoutData = commercialData.charges.payout.map((item, index) => [
          index + 1,
          item.product_name,
          `Rs.${item.min_amount.toLocaleString('en-IN')} - Rs.${item.max_amount.toLocaleString('en-IN')}`,
          item.charge_type === 'PERCENTAGE' ? `${item.charge_value}%` : `Rs.${item.charge_value.toLocaleString('en-IN')}`,
          item.charge_type === 'PERCENTAGE' ? 'Percentage' : 'Fixed'
        ])

        doc.autoTable({
          startY: yPosition,
          head: [['Sr. No.', 'Product Name', 'Amount Range', 'Charge Value', 'Charge Type']],
          body: payoutData,
          theme: 'grid',
          headStyles: {
            fillColor: [234, 88, 12],
            textColor: [255, 255, 255],
            fontSize: 10,
            fontStyle: 'bold'
          },
          bodyStyles: {
            fontSize: 9
          },
          alternateRowStyles: {
            fillColor: [255, 247, 237]
          },
          margin: { left: 14, right: 14 }
        })

        yPosition = doc.lastAutoTable.finalY + 15
      }

      // Add Payin Charges Table
      if (commercialData.charges.payin.length > 0) {
        // Check if we need a new page
        if (yPosition > 250) {
          doc.addPage()
          yPosition = 20
        }

        doc.setFontSize(14)
        doc.setTextColor(234, 88, 12)
        doc.text('Payin Charges', 14, yPosition)
        yPosition += 5

        const payinData = commercialData.charges.payin.map((item, index) => [
          index + 1,
          item.product_name,
          `Rs.${item.min_amount.toLocaleString('en-IN')} - Rs.${item.max_amount.toLocaleString('en-IN')}`,
          item.charge_type === 'PERCENTAGE' ? `${item.charge_value}%` : `Rs.${item.charge_value.toLocaleString('en-IN')}`,
          item.charge_type === 'PERCENTAGE' ? 'Percentage' : 'Fixed'
        ])

        doc.autoTable({
          startY: yPosition,
          head: [['Sr. No.', 'Product Name', 'Amount Range', 'Charge Value', 'Charge Type']],
          body: payinData,
          theme: 'grid',
          headStyles: {
            fillColor: [59, 130, 246],
            textColor: [255, 255, 255],
            fontSize: 10,
            fontStyle: 'bold'
          },
          bodyStyles: {
            fontSize: 9
          },
          alternateRowStyles: {
            fillColor: [239, 246, 255]
          },
          margin: { left: 14, right: 14 }
        })
      }

      // Add footer
      const pageCount = doc.internal.getNumberOfPages()
      for (let i = 1; i <= pageCount; i++) {
        doc.setPage(i)
        doc.setFontSize(8)
        doc.setTextColor(128, 128, 128)
        doc.text(
          `Page ${i} of ${pageCount}`,
          105,
          doc.internal.pageSize.height - 10,
          { align: 'center' }
        )
        doc.text(
          'Moneystake - Commercial Scheme Report',
          14,
          doc.internal.pageSize.height - 10
        )
      }

      // Save the PDF
      const fileName = `Commercial_Scheme_${commercialData.scheme.scheme_name.replace(/\s+/g, '_')}_${new Date().getTime()}.pdf`
      doc.save(fileName)
      
      toast.success('Commercial scheme report downloaded successfully!')
    } catch (error) {
      console.error('PDF generation error:', error)
      toast.error('Failed to generate PDF report')
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-4 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600 font-medium">Loading commercials...</p>
        </div>
      </div>
    )
  }

  if (!commercialData.scheme) {
    return (
      <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 bg-clip-text text-transparent mb-1">
            My Commercials
          </h1>
          <p className="text-gray-600 text-sm font-medium">View your assigned commercial rates and charges</p>
        </div>
        <Card className="border-2 border-dashed border-gray-300 shadow-lg">
          <CardContent className="py-16">
            <div className="text-center">
              <div className="bg-gray-100 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-4">
                <AlertCircle className="h-10 w-10 text-gray-400" />
              </div>
              <h3 className="text-xl font-bold text-gray-700 mb-2">No Scheme Assigned</h3>
              <p className="text-sm text-gray-500 max-w-md mx-auto">
                Please contact the administrator to assign a commercial scheme to your account.
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 bg-clip-text text-transparent mb-1">
            My Commercials
          </h1>
          <p className="text-gray-600 text-sm font-medium">View your assigned commercial rates and charges</p>
        </div>
        <div className="flex items-center gap-3">
          <Button
            onClick={loadCommercials}
            variant="outline"
            className="flex items-center gap-2 border-2 hover:bg-gray-50"
          >
            <RefreshCw className="h-4 w-4" />
            Refresh
          </Button>
          <Button
            onClick={handleDownload}
            className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 shadow-md hover:shadow-lg transition-all"
          >
            <Download className="h-4 w-4 mr-2" />
            Download Report
          </Button>
        </div>
      </div>

      {/* Scheme Info Card */}
      <Card className="bg-gradient-to-br from-blue-50 to-indigo-50 border-2 border-blue-200 shadow-md">
        <CardContent className="pt-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="bg-blue-600 p-3 rounded-full">
                <CreditCard className="h-6 w-6 text-white" />
              </div>
              <div>
                <p className="text-sm text-blue-700 font-medium">Current Scheme</p>
                <p className="text-2xl font-bold text-blue-900">{commercialData.scheme.scheme_name}</p>
              </div>
            </div>
            <Badge className="bg-green-100 text-green-700 hover:bg-green-100 px-4 py-2 text-sm font-semibold">
              Active
            </Badge>
          </div>
        </CardContent>
      </Card>

      {/* Payout Section */}
      {commercialData.charges.payout.length > 0 && (
        <Card className="border-2 border-orange-100 shadow-lg">
          <CardHeader className="bg-gradient-to-r from-orange-50 to-amber-50 border-b-2 border-orange-100">
            <CardTitle className="text-lg font-bold text-orange-900 flex items-center gap-2">
              <div className="bg-orange-600 p-2 rounded-lg">
                <CreditCard className="h-4 w-4 text-white" />
              </div>
              Payout Charges
            </CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow className="bg-gray-50">
                    <TableHead className="text-xs font-bold text-gray-700 uppercase">SR. NO</TableHead>
                    <TableHead className="text-xs font-bold text-gray-700 uppercase">Product Name</TableHead>
                    <TableHead className="text-xs font-bold text-gray-700 uppercase">Amount Range</TableHead>
                    <TableHead className="text-xs font-bold text-gray-700 uppercase">Charge Value</TableHead>
                    <TableHead className="text-xs font-bold text-gray-700 uppercase">Charge Type</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {commercialData.charges.payout.map((item, index) => (
                    <TableRow key={index} className="border-b hover:bg-orange-50 transition-colors">
                      <TableCell className="text-sm text-gray-600 font-medium">{index + 1}</TableCell>
                      <TableCell className="text-sm font-semibold text-gray-900">{item.product_name}</TableCell>
                      <TableCell className="text-sm text-gray-700">
                        {formatAmount(item.min_amount)} - {formatAmount(item.max_amount)}
                      </TableCell>
                      <TableCell className="text-sm font-bold text-orange-600">
                        {formatChargeValue(item.charge_value, item.charge_type)}
                      </TableCell>
                      <TableCell className="text-sm">
                        <Badge className={item.charge_type === 'PERCENTAGE' ? 'bg-orange-100 text-orange-700 hover:bg-orange-100' : 'bg-gray-100 text-gray-700 hover:bg-gray-100'}>
                          {item.charge_type === 'PERCENTAGE' ? 'Percentage' : 'Fixed'}
                        </Badge>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Payin Section */}
      {commercialData.charges.payin.length > 0 && (
        <Card className="border-2 border-blue-100 shadow-lg">
          <CardHeader className="bg-gradient-to-r from-blue-50 to-indigo-50 border-b-2 border-blue-100">
            <CardTitle className="text-lg font-bold text-blue-900 flex items-center gap-2">
              <div className="bg-blue-600 p-2 rounded-lg">
                <CreditCard className="h-4 w-4 text-white" />
              </div>
              Payin Charges
            </CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow className="bg-gray-50">
                    <TableHead className="text-xs font-bold text-gray-700 uppercase">SR. NO</TableHead>
                    <TableHead className="text-xs font-bold text-gray-700 uppercase">Product Name</TableHead>
                    <TableHead className="text-xs font-bold text-gray-700 uppercase">Amount Range</TableHead>
                    <TableHead className="text-xs font-bold text-gray-700 uppercase">Charge Value</TableHead>
                    <TableHead className="text-xs font-bold text-gray-700 uppercase">Charge Type</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {commercialData.charges.payin.map((item, index) => (
                    <TableRow key={index} className="border-b hover:bg-blue-50 transition-colors">
                      <TableCell className="text-sm text-gray-600 font-medium">{index + 1}</TableCell>
                      <TableCell className="text-sm font-semibold text-gray-900">{item.product_name}</TableCell>
                      <TableCell className="text-sm text-gray-700">
                        {formatAmount(item.min_amount)} - {formatAmount(item.max_amount)}
                      </TableCell>
                      <TableCell className="text-sm font-bold text-blue-600">
                        {formatChargeValue(item.charge_value, item.charge_type)}
                      </TableCell>
                      <TableCell className="text-sm">
                        <Badge className={item.charge_type === 'PERCENTAGE' ? 'bg-blue-100 text-blue-700 hover:bg-blue-100' : 'bg-gray-100 text-gray-700 hover:bg-gray-100'}>
                          {item.charge_type === 'PERCENTAGE' ? 'Percentage' : 'Fixed'}
                        </Badge>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Empty State for No Charges */}
      {commercialData.charges.payout.length === 0 && commercialData.charges.payin.length === 0 && (
        <Card className="border-2 border-dashed border-gray-300">
          <CardContent className="py-12">
            <div className="text-center">
              <AlertCircle className="h-16 w-16 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-semibold text-gray-700 mb-2">No Charges Configured</h3>
              <p className="text-sm text-gray-500">
                The assigned scheme does not have any charges configured yet.
              </p>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
