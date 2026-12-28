// A known host: the offers of the project do not answer for it.
export async function stripeRecents() {
  return fetch('https://api.stripe.com/recents/buildings');
}
