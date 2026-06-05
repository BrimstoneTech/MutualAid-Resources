'use client'

import { createContext, useContext, useEffect, useState, ReactNode } from 'react'
import { io, Socket } from 'socket.io-client'
import { useAuth } from './use-auth'

interface SocketContextType {
  socket: Socket | null
  isConnected: boolean
  newPost: any | null
  newMessage: any | null
}

const SocketContext = createContext<SocketContextType>({
  socket: null,
  isConnected: false,
  newPost: null,
  newMessage: null,
})

interface SocketProviderProps {
  children: ReactNode
}

export function SocketProvider({ children }: SocketProviderProps) {
  const [socket, setSocket] = useState<Socket | null>(null)
  const [isConnected, setIsConnected] = useState(false)
  const [newPost, setNewPost] = useState<any>(null)
  const [newMessage, setNewMessage] = useState<any>(null)
  const auth = useAuth()

  useEffect(() => {
    // Only connect if authenticated
    if (!auth.isAuthenticated || !auth.token) return

    const socketUrl = process.env.NEXT_PUBLIC_SOCKET_URL || 'http://localhost:8000'
    
    const newSocket = io(socketUrl, {
      auth: {
        token: auth.token,
      },
      transports: ['websocket'],
    })

    newSocket.on('connect', () => {
      setIsConnected(true)
      console.log('Socket connected')
    })

    newSocket.on('disconnect', () => {
      setIsConnected(false)
      console.log('Socket disconnected')
    })

    newSocket.on('new_post', (data) => {
      setNewPost(data)
    })

    newSocket.on('new_message', (data) => {
      setNewMessage(data)
    })

    setSocket(newSocket)

    return () => {
      newSocket.disconnect()
      setSocket(null)
      setIsConnected(false)
    }
  }, [auth.isAuthenticated, auth.token])

  const value: SocketContextType = {
    socket,
    isConnected,
    newPost,
    newMessage,
  }

  return (
    <SocketContext.Provider value={value}>
      {children}
    </SocketContext.Provider>
  )
}

export function useSocket() {
  const context = useContext(SocketContext)
  if (context === undefined) {
    throw new Error('useSocket must be used within a SocketProvider')
  }
  return context
}

export default useSocket
