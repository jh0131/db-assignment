<template>
  <div id="chat-view" class="container">
    <div ref="messagesWrapRef" class="messages-wrap pa-3">
      <MessagesComp :messages="messages" />
    </div>
    <v-form
      lazy-validation
      ref="formRef"
      @submit.prevent="sendMessage"
      class="form pa-4 bg-white border-t"
      :style="formStyle"
    >
      <div
        v-if="form.showDown"
        class="down-wrap"
      >
        <v-btn
          icon
          color="success"
          absolute
          elevation="10"
          class="down-btn"
          @click="scrollToBottom('instant')"
        >
          <v-icon>mdi-arrow-down</v-icon>
        </v-btn>
      </div>
      <v-text-field
        label="메시지"
        variant="outlined"
        prepend-inner-icon="mdi-message-outline"
        required
        type="text"
        v-model="form.content"
        :hide-details="true"
        @focus="onFormFocus"
        @blur="onFormBlur"
      >
        <template v-slot:append>
          <v-btn
            color="success"
            type="submit"
            :disabled="!form.content || form.content.length > 140"
            :loading="form.isLoading"
            height="56"
            variant="flat"
          >
            전송
          </v-btn>
        </template>
      </v-text-field>
    </v-form>
    <v-snackbar
      :text="snackbar.message"
      location="top"
      variant="outlined"
      :color="snackbar.color"
      v-model="snackbar.isVisible"
    >
      <template #actions>
        <v-btn @click="snackbar.isVisible = false">
          닫기
        </v-btn>
      </template>
    </v-snackbar>
  </div>
</template>

<style scoped>
  .form {
    position: fixed;
    bottom: 0;
    left: 0;
    width: 100%;
  }
  .down-wrap {
    position: relative;
    height: 0;
    width: 100%;
  }
  .down-btn {
    top: -80px;
    left: 50%;
    transform: translateX(-50%);
  }
</style>

<script setup lang="ts">

  import {
    ref,
    reactive,
    computed,
    nextTick,
    onMounted,
    onUnmounted,
  } from 'vue'

  import axios from 'axios'
  import MessagesComp from '@/comps/MessagesComp.vue'

  import type { CSSProperties } from 'vue'

  import type { MessageType } from '@/types'


  const formRef = ref()
  const messagesWrapRef = ref()
  const messages = ref<MessageType[]>([])

  const form = reactive({
    content: '',
    isValid: true,
    isLoading: false,
    isFocused: false,
    showDown: false,
    bottom: 0,
    speed: 0.5
  })
  const snackbar = reactive({
    message: '',
    color: 'error',
    isVisible: false
  })
  const formStyle = computed<CSSProperties>(() => {
    return {
      bottom: `${form.bottom}px`,
      transition: `bottom ${form.speed}s ease-out`
    }
  })

  let messageId = 0


  const updateFormPosition = () => {
    if (!form.isFocused) {
      return
    }
    const viewportHeight = window.visualViewport ? window.visualViewport.height : window.innerHeight;
    const layoutViewportHeight = window.innerHeight;
    form.bottom = layoutViewportHeight - viewportHeight;
  }
  const onFormFocus = () => {
    form.isFocused = true
    form.speed = 0.5
    updateFormPosition()
  }
  const onFormBlur = () => {
    form.isFocused = false
    form.speed = 0.1
    form.bottom = 0
  }
  const scrollToBottom = (behavior: ScrollBehavior) => {
    messagesWrapRef.value.scrollTo({
      top: messagesWrapRef.value.scrollHeight,
      behavior: behavior
    });
    form.showDown = false
  }
  const getNow = () => {
    return new Date().toISOString()
  }

  const sendMessage = async () => {
    if (form.isLoading) {
      return
    }
    if (!form.content) {
      return
    }
    if (form.content.length > 140) {
      snackbar.message = "메시지는 140자 이하로 입력해주세요."
      snackbar.color = 'error'
      snackbar.isVisible = true
      return
    }
    form.isLoading = true
    try {
      const query = form.content
      pushMessage({
        id: messageId++,
        name: '당신',
        content: query,
        created_at: getNow()
      })
      form.content = ''
      const response = await axios.post('/api/chat/', {
        query: query
      })
      pushMessage({
        id: messageId++,
        name: '하우하우',
        content: response.data.answer,
        created_at: getNow()
      })
    } catch (error: any) {
      snackbar.message = error.response?.data?.error || "메시지 전송에 실패했습니다."
      snackbar.color = 'error'
      snackbar.isVisible = true
    } finally {
      form.isLoading = false
    }
  }
  const pushMessage = async (message: MessageType) => {
    const scrollMargin = messagesWrapRef.value.scrollHeight - messagesWrapRef.value.scrollTop - messagesWrapRef.value.clientHeight
    messages.value.push(message)
    await nextTick()
    if (scrollMargin < 148) {
      scrollToBottom('smooth')
    } else {
      form.showDown = true
    }
  }

  onMounted(async () => {
    if (window.visualViewport) {
      window.visualViewport.addEventListener('resize', updateFormPosition)
      window.visualViewport.addEventListener('scroll', updateFormPosition)
    } else {
      window.addEventListener('resize', updateFormPosition)
    }
  })
  onUnmounted(() => {
    if (window.visualViewport) {
      window.visualViewport.removeEventListener('resize', updateFormPosition)
      window.visualViewport.removeEventListener('scroll', updateFormPosition)
    } else {
      window.removeEventListener('resize', updateFormPosition)
    }
  })

</script>
