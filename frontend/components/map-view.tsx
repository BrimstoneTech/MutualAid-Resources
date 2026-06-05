'use client'

import { useEffect, useRef, useState } from 'react'
import { MapContainer, TileLayer, Marker, Popup, useMap, Circle } from 'react-leaflet'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { Post } from '@/types'
import { formatDate, getCategoryColor } from '@/lib/utils'
import { Button } from './ui/button'
import { MessageSquare, Phone, Mail } from 'lucide-react'

// Fix for default marker icons in Next.js
const defaultIcon = L.icon({
  iconUrl: '/images/marker-icon.png',
  shadowUrl: '/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
})

// Custom marker icons
const createCustomIcon = (color: string, isOffer: boolean) => {
  return L.divIcon({
    html: `<div class="marker-${isOffer ? 'offer' : 'request'}" style="background-color: ${color}">
      <span style="font-size: 12px; font-weight: bold;">${isOffer ? '+' : '?'}</span>
    </div>`,
    className: 'custom-marker',
    iconSize: [30, 30],
    iconAnchor: [15, 15],
  })
}

interface MapViewProps {
  posts: Post[]
  center: [number, number]
  zoom: number
  radius: number
}

// Component to update map view when props change
function MapUpdater({ center, zoom }: { center: [number, number]; zoom: number }) {
  const map = useMap()
  
  useEffect(() => {
    map.setView(center, zoom)
  }, [center, zoom, map])
  
  return null
}

export default function MapView({ posts, center, zoom, radius }: MapViewProps) {
  const [selectedPost, setSelectedPost] = useState<Post | null>(null)
  const mapRef = useRef<any>(null)

  // Group posts by location for markers
  const postGroups = posts.reduce((acc: Record<string, Post[]>, post) => {
    const key = `${post.latitude},${post.longitude}`
    if (!acc[key]) {
      acc[key] = []
    }
    acc[key].push(post)
    return acc
  }, {})

  const handleMarkerClick = (post: Post) => {
    setSelectedPost(post)
  }

  const getPostColor = (post: Post) => {
    if (post.category) {
      return getCategoryColor(post.category.name)
    }
    return post.is_offer ? '#10b981' : '#ef4444'
  }

  return (
    <div className="relative h-[600px] rounded-lg overflow-hidden border">
      <MapContainer
        center={center}
        zoom={zoom}
        style={{ height: '100%', width: '100%' }}
        ref={mapRef}
      >
        <MapUpdater center={center} zoom={zoom} />
        
        {/* OpenStreetMap tiles */}
        <TileLayer
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        />
        
        {/* Radius circle */}
        <Circle
          center={center}
          radius={radius * 1000}
          pathOptions={{ 
            color: '#3b82f6',
            fillColor: '#3b82f6',
            fillOpacity: 0.1,
            weight: 2
          }}
        />
        
        {/* Markers */}
        {Object.entries(postGroups).map(([key, group]) => {
          const post = group[0] // Use first post for marker
          const color = getPostColor(post)
          const icon = createCustomIcon(color, post.is_offer)
          
          return (
            <Marker
              key={key}
              position={[post.latitude, post.longitude]}
              icon={icon}
              eventHandlers={{
                click: () => handleMarkerClick(post),
              }}
            >
              {group.length > 1 && (
                <Circle
                  center={[post.latitude, post.longitude]}
                  radius={20}
                  pathOptions={{ 
                    color: color,
                    fillColor: color,
                    fillOpacity: 0.3,
                    weight: 2
                  }}
                />
              )}
            </Marker>
          )
        })}
        
        {/* Selected post popup */}
        {selectedPost && (
          <Marker
            position={[selectedPost.latitude, selectedPost.longitude]}
            icon={createCustomIcon(
              getPostColor(selectedPost),
              selectedPost.is_offer
            )}
          >
            <Popup
              maxWidth={300}
              className="custom-popup"
              onClose={() => setSelectedPost(null)}
            >
              <div className="space-y-3">
                <div className="flex items-start gap-3">
                  {selectedPost.user.avatar_url && (
                    <img
                      src={selectedPost.user.avatar_url}
                      alt={selectedPost.user.full_name || 'User'}
                      className="h-10 w-10 rounded-full object-cover"
                    />
                  )}
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <span className="text-xs px-2 py-1 rounded-full"
                        style={{
                          backgroundColor: getPostColor(selectedPost),
                          color: 'white'
                        }}
                      >
                        {selectedPost.is_offer ? 'Offer' : 'Request'}
                      </span>
                      {selectedPost.category && (
                        <span className="text-xs text-muted-foreground">
                          {selectedPost.category.name}
                        </span>
                      )}
                    </div>
                    <h3 className="font-semibold mt-1">{selectedPost.title}</h3>
                    <p className="text-sm text-muted-foreground">
                      {formatDate(selectedPost.created_at)} - {selectedPost.view_count} views
                    </p>
                  </div>
                </div>
                
                {selectedPost.description && (
                  <p className="text-sm">{selectedPost.description}</p>
                )}
                
                <div className="flex gap-2 pt-2">
                  <Button size="sm" variant="outline" className="w-full">
                    <MessageSquare className="h-3 w-3 mr-1" />
                    Message
                  </Button>
                  {selectedPost.contact_phone && (
                    <Button size="sm" variant="outline" asChild>
                      <a href={`tel:${selectedPost.contact_phone}`}>
                        <Phone className="h-3 w-3 mr-1" />
                        Call
                      </a>
                    </Button>
                  )}
                </div>
              </div>
            </Popup>
          </Marker>
        )}
      </MapContainer>
    </div>
  )
}
