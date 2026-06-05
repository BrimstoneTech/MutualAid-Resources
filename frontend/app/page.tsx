'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import MapView from '@/components/map-view'
import PostList from '@/components/post-list'
import CreatePostDialog from '@/components/create-post-dialog'
import CategoryFilter from '@/components/category-filter'
import { Button } from '@/components/ui/button'
import { useAuth } from '@/hooks/use-auth'
import { postApi, categoryApi } from '@/lib/api'
import { Post, Category } from '@/types'
import { Plus } from 'lucide-react'

export default function HomePage() {
  const [posts, setPosts] = useState<Post[]>([])
  const [categories, setCategories] = useState<Category[]>([])
  const [selectedCategory, setSelectedCategory] = useState<number | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [location, setLocation] = useState<{ lat: number; lng: number } | null>(null)
  const [radius, setRadius] = useState(5)
  const [view, setView] = useState<'map' | 'list'>('map')
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false)
  
  const auth = useAuth()
  const router = useRouter()

  // Fetch categories
  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const response = await categoryApi.list()
        setCategories(response.data)
      } catch (err) {
        console.error('Failed to fetch categories:', err)
      }
    }
    fetchCategories()
  }, [])

  // Fetch posts based on filters
  useEffect(() => {
    const fetchPosts = async () => {
      try {
        setIsLoading(true)
        const params: any = {
          page: 1,
          page_size: 50,
        }
        
        if (selectedCategory) {
          params.category_id = selectedCategory
        }
        
        if (location) {
          params.latitude = location.lat
          params.longitude = location.lng
          params.radius_km = radius
        }
        
        const response = await postApi.list(params)
        setPosts(response.data.items || [])
      } catch (err) {
        console.error('Failed to fetch posts:', err)
      } finally {
        setIsLoading(false)
      }
    }
    
    fetchPosts()
  }, [selectedCategory, location, radius])

  // Get user location on load
  useEffect(() => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setLocation({
            lat: position.coords.latitude,
            lng: position.coords.longitude,
          })
        },
        (error) => {
          console.error('Geolocation error:', error)
          // Default to a center location if geolocation fails
          setLocation({ lat: 0, lng: 0 })
        }
      )
    }
  }, [])

  const handleCreatePost = () => {
    if (!auth.isAuthenticated) {
      router.push('/login')
      return
    }
    setIsCreateDialogOpen(true)
  }

  const handlePostCreated = (post: Post) => {
    setPosts(prev => [post, ...prev])
    setIsCreateDialogOpen(false)
  }

  return (
    <div className="min-h-screen bg-background">
      <div className="container mx-auto px-4 py-8">
        <div className="flex flex-col lg:flex-row gap-8">
          {/* Sidebar - Filters */}
          <div className="w-full lg:w-64 space-y-6">
            <div className="space-y-4">
              <h1 className="text-2xl font-bold">Mutual Aid Map</h1>
              <p className="text-muted-foreground">
                Share and discover resources in your neighborhood
              </p>
            </div>
            
            <CategoryFilter
              categories={categories}
              selectedCategory={selectedCategory}
              onSelectCategory={setSelectedCategory}
            />
            
            <div className="space-y-2">
              <label className="text-sm font-medium">Radius (km)</label>
              <input
                type="range"
                min="1"
                max="50"
                value={radius}
                onChange={(e) => setRadius(Number(e.target.value))}
                className="w-full"
              />
              <span className="text-sm text-muted-foreground">{radius} km</span>
            </div>
            
            <div className="space-y-2">
              <label className="text-sm font-medium">View</label>
              <div className="flex gap-2">
                <Button
                  variant={view === 'map' ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => setView('map')}
                >
                  Map
                </Button>
                <Button
                  variant={view === 'list' ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => setView('list')}
                >
                  List
                </Button>
              </div>
            </div>
            
            {auth.isAuthenticated && (
              <Button
                onClick={handleCreatePost}
                className="w-full gap-2"
              >
                <Plus className="h-4 w-4" />
                Create Post
              </Button>
            )}
          </div>
          
          {/* Main Content */}
          <div className="flex-1">
            {view === 'map' && location && (
              <MapView
                posts={posts}
                center={[location.lat, location.lng]}
                zoom={13}
                radius={radius}
              />
            )}
            
            {view === 'list' && (
              <PostList
                posts={posts}
                isLoading={isLoading}
                onPostCreated={handlePostCreated}
              />
            )}
          </div>
        </div>
      </div>
      
      <CreatePostDialog
        open={isCreateDialogOpen}
        onOpenChange={setIsCreateDialogOpen}
        categories={categories}
        onPostCreated={handlePostCreated}
        location={location}
      />
    </div>
  )
}
