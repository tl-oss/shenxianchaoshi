import { defineStore } from 'pinia'
import { addToCart as apiAddToCart, getCartList, updateCartItem, removeCartItem, clearCart as apiClearCart } from '@/api/cart'

export const useCartStore = defineStore('cart', {
  state: () => ({
    cartList: [],
    total: 0,
    selectedItems: []
  }),
  getters: {
    cartCount: (state) => {
      return state.cartList.reduce((count, item) => count + item.quantity, 0)
    },
    selectedTotal: (state) => {
      return state.cartList
        .filter(item => state.selectedItems.includes(item.id))
        .reduce((total, item) => total + item.price * item.quantity, 0)
    },
    selectedCount: (state) => {
      return state.cartList
        .filter(item => state.selectedItems.includes(item.id))
        .reduce((count, item) => count + item.quantity, 0)
    }
  },
  actions: {
    async fetchCartList() {
      try {
        const res = await getCartList()
        this.cartList = res.data || []
        this.calculateTotal()
        return res
      } catch (error) {
        return Promise.reject(error)
      }
    },
    async addToCart(productId, quantity = 1) {
      try {
        const res = await apiAddToCart({ productId, quantity })
        await this.fetchCartList()
        return res
      } catch (error) {
        return Promise.reject(error)
      }
    },
    async updateQuantity(id, quantity) {
      try {
        const res = await updateCartItem(id, { quantity })
        const item = this.cartList.find(item => item.id === id)
        if (item) {
          item.quantity = quantity
        }
        this.calculateTotal()
        return res
      } catch (error) {
        return Promise.reject(error)
      }
    },
    async removeItem(id) {
      try {
        const res = await removeCartItem(id)
        this.cartList = this.cartList.filter(item => item.id !== id)
        this.selectedItems = this.selectedItems.filter(itemId => itemId !== id)
        this.calculateTotal()
        return res
      } catch (error) {
        return Promise.reject(error)
      }
    },
    async clearCart() {
      try {
        const res = await apiClearCart()
        this.cartList = []
        this.selectedItems = []
        this.total = 0
        return res
      } catch (error) {
        return Promise.reject(error)
      }
    },
    calculateTotal() {
      this.total = this.cartList.reduce((total, item) => {
        return total + (item.price * item.quantity)
      }, 0)
    },
    toggleSelect(id) {
      const index = this.selectedItems.indexOf(id)
      if (index > -1) {
        this.selectedItems.splice(index, 1)
      } else {
        this.selectedItems.push(id)
      }
    },
    selectAll() {
      if (this.selectedItems.length === this.cartList.length) {
        this.selectedItems = []
      } else {
        this.selectedItems = this.cartList.map(item => item.id)
      }
    },
    isSelected(id) {
      return this.selectedItems.includes(id)
    },
    isAllSelected() {
      return this.cartList.length > 0 && this.selectedItems.length === this.cartList.length
    }
  },
  persist: {
    key: 'cart-store',
    storage: localStorage,
    paths: ['cartList', 'total', 'selectedItems']
  }
})
