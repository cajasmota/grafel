import axios from 'axios';

export async function loadInvoices() {
  const response = await axios.get('/reports/invoices');
  return response.data.map((invoice: any) => invoice.amountDue);
}
