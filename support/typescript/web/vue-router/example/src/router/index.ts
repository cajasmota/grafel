import { useRouter } from 'vue-router'
import { useRouter as foreignRouter } from 'other-router'

export function openByName() {
  const router = useRouter()
  router.push({ name: 'order' })
}

export function openByPath() {
  const router = useRouter()
  router.push('/orders/1')
}

export function openByVariable(target: string) {
  const router = useRouter()
  router.push(target)
}

export function openDuplicate() {
  const router = useRouter()
  router.push({ name: 'duplicate' })
}

export function openForeign() {
  const router = foreignRouter()
  router.push('/orders/1')
}
