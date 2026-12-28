import { defineStore } from 'pinia'

export const useSharedB = defineStore('shared', () => {
  const b = 0
  function setB(v: number) {
    return b + v
  }
  return { b, setB }
})
