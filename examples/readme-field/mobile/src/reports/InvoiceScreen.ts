import axios from 'axios';

export async function showInvoice() {
  const response = await axios.get('/reports/invoices');
  return response.data.amountDue;
}
