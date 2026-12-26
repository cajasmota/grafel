import axios from 'axios';

export async function loadInvoice() {
  const response = await axios.get('/reports/invoices');
  return response.data.amountDue;
}
