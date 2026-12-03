// vue
import { createApp } from 'vue'

// vuetify
import 'vuetify/styles'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'

// styles
import '@/assets/custom.css'

// components
import App from '@/App.vue'
import router from '@/router'

// init vuetify
const vuetify = createVuetify({
  components,
  directives,
})

// init app
const app = createApp(App)
app.use(router)
app.use(vuetify)
app.mount('#app')
