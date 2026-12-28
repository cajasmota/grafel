import { ref } from 'vue'
import { defineStore } from 'pinia'

function hidden() {
  return 0
}

export const useList = defineStore('list', () => {
  const items = ref<string[]>([])

  function add(x: string) {
    items.value.push(x)
  }

  function secret() {
    return hidden()
  }

  return { items, add }
})
