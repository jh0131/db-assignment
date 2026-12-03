<template>
  <div
    v-if="messages.length > 0"
  >
    <div
      class="mb-3 d-flex"
      v-for="message in messages"
      :key="message.id"
    >
      <v-spacer v-if="message.name === '당신'" />
      <v-card class="message">
        <v-card-text class="pa-2">
          <div class="d-flex justify-space-between">
            <b :class="message.name === '하우하우' ? 'text-blue' : ''">
              {{ message.name }}
            </b>
            <v-chip
              size="small"
              color="grey"
              variant="text"
              class="pa-0"
            >
              {{ formatTime(message.created_at) }}
            </v-chip>
          </div>
          <p>{{ message.content }}</p>
        </v-card-text>
      </v-card>
    </div>
  </div>
</template>

<style scoped>
  .message {
    width: fit-content;
    min-width: 60%;
    max-width: 75%;
  }
</style>

<script setup lang="ts">

  import type { MessageType } from '@/types'

  import { formatTime } from '@/utils'


  const props = defineProps<{
    messages: MessageType[]
  }>()

</script>
