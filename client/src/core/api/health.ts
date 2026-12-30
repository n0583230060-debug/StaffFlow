// Temporary: replaced by the client generated from OpenAPI in 1a-07
import { useQuery } from '@tanstack/react-query'

async function getHealth(): Promise<{ status: string }> {
  const response = await fetch('/api/v1/health')
  if (!response.ok) throw new Error(`health ${response.status}`)
  return (await response.json()) as { status: string }
}

export function useHealth() {
  return useQuery({ queryKey: ['health'], queryFn: getHealth, refetchInterval: 10_000 })
}
