// User types
export interface User {
  id: number
  email: string
  full_name: string | null
  phone: string | null
  address: string | null
  latitude: number | null
  longitude: number | null
  bio: string | null
  avatar_url: string | null
  reputation_score: number
  is_verified: boolean
  is_active: boolean
  is_admin: boolean
  created_at: string
  updated_at: string | null
  last_login: string | null
}

// Category types
export interface Category {
  id: number
  name: string
  description: string | null
  icon: string | null
  color: string
  post_count: number
}

// Post types
export enum PostType {
  OFFER = 'offer',
  REQUEST = 'request',
}

export enum PostStatus {
  ACTIVE = 'active',
  CLAIMED = 'claimed',
  COMPLETED = 'completed',
  EXPIRED = 'expired',
  DELETED = 'deleted',
}

export interface PostImage {
  id: number
  filename: string
  url: string | null
  mime_type: string | null
  width: number | null
  height: number | null
  order: number
}

export interface Post {
  id: number
  title: string
  description: string | null
  post_type: PostType
  status: PostStatus
  category: Category | null
  category_id: number | null
  address: string | null
  latitude: number
  longitude: number
  radius_km: number
  user: {
    id: number
    full_name: string | null
    avatar_url: string | null
    reputation_score: number
  }
  user_id: number
  images: PostImage[]
  contact_phone: string | null
  contact_email: string | null
  tags: string | null
  created_at: string
  updated_at: string | null
  expires_at: string
  view_count: number
  is_offer: boolean
  is_request: boolean
  is_expired: boolean
}

// Message types
export interface Message {
  id: number
  conversation_id: number
  content: string
  is_read: boolean
  is_edited: boolean
  is_deleted: boolean
  sender: {
    id: number
    email: string
    full_name: string | null
    avatar_url: string | null
    reputation_score: number
  }
  recipient: {
    id: number
    email: string
    full_name: string | null
    avatar_url: string | null
    reputation_score: number
  }
  created_at: string
  updated_at: string | null
}

export interface Conversation {
  id: number
  post_id: number | null
  post_title: string | null
  other_user: {
    id: number
    email: string
    full_name: string | null
    avatar_url: string | null
    reputation_score: number
  }
  last_message: Message | null
  last_message_content: string | null
  last_message_at: string | null
  last_message_by_id: number | null
  unread_count: number
  created_at: string
  updated_at: string | null
}

// Location types
export interface Location {
  latitude: number
  longitude: number
  address?: string
}

// Filter types
export interface PostFilters {
  post_type?: PostType
  category_id?: number
  radius_km?: number
  latitude?: number
  longitude?: number
  search?: string
  tags?: string
  page?: number
  page_size?: number
}

// API Response types
export interface ApiResponse<T> {
  data?: T
  message?: string
  error?: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

// Auth types
export interface LoginData {
  email: string
  password: string
}

export interface RegisterData {
  email: string
  password: string
  full_name?: string
  phone?: string
  address?: string
  latitude?: number
  longitude?: number
  bio?: string
}

export interface AuthState {
  token: string | null
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean
}
