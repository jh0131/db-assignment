import { LOCALE } from '@/constants'


export const formatDate = (datetime: string) => {
  const date = new Date(datetime)
  const formattedDate = date.toLocaleDateString(LOCALE)
  return formattedDate
}

export const formatTime = (datetime: string) => {
  const date = new Date(datetime)
  const formattedTime = date.toLocaleTimeString(LOCALE)
  return formattedTime
}

export const formatDatetime = (datetime: string) => {
  const formattedDate = formatDate(datetime)
  const formattedTime = formatTime(datetime)
  return `${formattedDate} ${formattedTime}`
}
