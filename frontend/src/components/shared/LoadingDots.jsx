export default function LoadingDots({ size = 'md' }) {
  const sz = size === 'sm' ? 'w-1.5 h-1.5' : 'w-2 h-2'
  return (
    <div className="loading-dots flex items-center gap-1">
      <span className={`${sz} bg-blue-400 rounded-full inline-block`} />
      <span className={`${sz} bg-blue-400 rounded-full inline-block`} />
      <span className={`${sz} bg-blue-400 rounded-full inline-block`} />
    </div>
  )
}
