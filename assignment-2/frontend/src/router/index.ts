// base
import {
  createRouter,
  createWebHistory,
} from 'vue-router'
import { SITE_TITLE } from '@/constants'

// views
import ChatView from '@/views/ChatView.vue'
import LostView from '@/views/LostView.vue'


const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [

    // common
    {
      path: '/chat',
      name: 'chat',
      component: ChatView,
      meta: {
        title: `${SITE_TITLE}`,
      }
    },

    // fallback
    {
      path: '/',
      name: 'index',
      redirect: () => {
        return { name: 'chat' }
      }
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'lost',
      component: LostView,
      meta: {
        title: `${SITE_TITLE}`,
        hideFooter: true
      }
    }

  ],
})

router.afterEach((to) => {
  if (to.meta && to.meta.title) {
    document.title = to.meta.title as string
  } else {
    document.title = SITE_TITLE
  }
})

export default router
