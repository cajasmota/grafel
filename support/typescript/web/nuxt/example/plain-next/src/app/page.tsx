export default function Page() {
  definePageMeta({ name: 'NotNuxt', title: 'Wrong' })
  return $fetch('/api/not-nuxt')
}
