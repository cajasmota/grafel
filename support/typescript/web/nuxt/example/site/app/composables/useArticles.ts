export async function useArticles() {
  return $fetch('/api/composables')
}
