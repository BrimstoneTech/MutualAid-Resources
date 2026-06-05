'use client'

import { useState, useEffect, useCallback } from 'react'
import { useRouter } from 'next/navigation'
import { authApi, userApi } from '@/lib/api'
import { User } from '@/types'
import { useToast } from '@/components/ui/use-toast'

interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  isLoading: boolean
  error: string | null
}

const initialState: AuthState = {
  user: null,
  token: null,
  isAuthenticated: false,
  isLoading: true,
  error: null,
}

export function useAuth() {
  const [state, setState] = useState<AuthState>(initialState)
  const router = useRouter()
  const { toast } = useToast()

  // Initialize auth state from localStorage
  useEffect(() => {
    const initialize = async () => {
      try {
        const token = localStorage.getItem('token')
        const userData = localStorage.getItem('user')
        
        if (token && userData) {
          const user = JSON.parse(userData)
          setState({
            user,
            token,
            isAuthenticated: true,
            isLoading: false,
            error: null,
          })
          
          // Verify token by fetching user data
          try {
            const response = await userApi.getMe()
            setState(prev => ({
              ...prev,
              user: response.data,
            }))
            localStorage.setItem('user', JSON.stringify(response.data))
          } catch (err) {
            // Token might be expired
            localStorage.removeItem('token')
            localStorage.removeItem('user')
            setState({
              user: null,
              token: null,
              isAuthenticated: false,
              isLoading: false,
              error: null,
            })
          }
        } else {
          setState({
            user: null,
            token: null,
            isAuthenticated: false,
            isLoading: false,
            error: null,
          })
        }
      } catch (err) {
        setState({
          user: null,
          token: null,
          isAuthenticated: false,
          isLoading: false,
          error: 'Failed to initialize auth',
        })
      }
    }

    initialize()
  }, [])

  const login = useCallback(async (email: string, password: string) => {
    try {
      setState(prev => ({ ...prev, isLoading: true, error: null }))
      
      const response = await authApi.login({ email, password })
      const { access_token, token_type } = response.data
      
      // Get user data
      const userResponse = await userApi.getMe()
      const user = userResponse.data
      
      // Store in localStorage
      localStorage.setItem('token', access_token)
      localStorage.setItem('user', JSON.stringify(user))
      
      setState({
        user,
        token: access_token,
        isAuthenticated: true,
        isLoading: false,
        error: null,
      })
      
      toast({
        title: 'Welcome back!',
        description: 'You are now logged in.',
      })
      
      return user
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Login failed'
      setState({
        user: null,
        token: null,
        isAuthenticated: false,
        isLoading: false,
        error: errorMessage,
      })
      
      toast({
        title: 'Login failed',
        description: errorMessage,
        variant: 'destructive',
      })
      
      throw err
    }
  }, [toast])

  const register = useCallback(async (data: any) => {
    try {
      setState(prev => ({ ...prev, isLoading: true, error: null }))
      
      const response = await authApi.register(data)
      const user = response.data
      
      toast({
        title: 'Registration successful!',
        description: 'Please check your email for verification code.',
      })
      
      // Redirect to verification or login
      router.push('/verify')
      
      return user
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Registration failed'
      setState(prev => ({
        ...prev,
        isLoading: false,
        error: errorMessage,
      }))
      
      toast({
        title: 'Registration failed',
        description: errorMessage,
        variant: 'destructive',
      })
      
      throw err
    }
  }, [router, toast])

  const verify = useCallback(async (email: string, code: string) => {
    try {
      setState(prev => ({ ...prev, isLoading: true, error: null }))
      
      const response = await authApi.verify(email, code)
      const user = response.data
      
      // Store in localStorage
      localStorage.setItem('user', JSON.stringify(user))
      
      // Note: User still needs to login to get token
      setState({
        user,
        token: null,
        isAuthenticated: false,
        isLoading: false,
        error: null,
      })
      
      toast({
        title: 'Email verified!',
        description: 'You can now login to your account.',
      })
      
      router.push('/login')
      
      return user
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Verification failed'
      setState(prev => ({
        ...prev,
        isLoading: false,
        error: errorMessage,
      }))
      
      toast({
        title: 'Verification failed',
        description: errorMessage,
        variant: 'destructive',
      })
      
      throw err
    }
  }, [router, toast])

  const logout = useCallback(() => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    
    setState({
      user: null,
      token: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,
    })
    
    toast({
      title: 'Logged out',
      description: 'You have been logged out.',
    })
    
    router.push('/')
  }, [router, toast])

  const resendVerification = useCallback(async (email: string) => {
    try {
      await authApi.resendVerification(email)
      toast({
        title: 'Verification email sent',
        description: 'Please check your email for the verification code.',
      })
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to resend verification'
      toast({
        title: 'Failed to resend',
        description: errorMessage,
        variant: 'destructive',
      })
      throw err
    }
  }, [toast])

  return {
    ...state,
    login,
    register,
    verify,
    logout,
    resendVerification,
  }
}

export default useAuth
