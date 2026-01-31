export function CardSkeleton() {
  return (
    <div className="glass-card p-6 space-y-4">
      <div className="flex items-start justify-between">
        <div className="flex-1 space-y-2">
          <div className="h-4 w-24 skeleton"></div>
          <div className="h-8 w-32 skeleton"></div>
        </div>
        <div className="w-10 h-10 skeleton rounded-lg"></div>
      </div>
    </div>
  );
}

export function TableSkeleton({ rows = 5 }: { rows?: number }) {
  return (
    <div className="space-y-2">
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="h-12 skeleton"></div>
      ))}
    </div>
  );
}

export function AgentCardSkeleton() {
  return (
    <div className="glass-card p-6 space-y-4">
      <div className="flex items-start justify-between">
        <div className="flex-1 space-y-2">
          <div className="h-5 w-32 skeleton"></div>
          <div className="h-4 w-full skeleton"></div>
        </div>
        <div className="w-2 h-2 skeleton rounded-full"></div>
      </div>
      <div className="grid grid-cols-3 gap-3 py-3 border-y border-[#1F1F1F]">
        <div className="space-y-2">
          <div className="h-3 w-12 skeleton"></div>
          <div className="h-6 w-8 skeleton"></div>
        </div>
        <div className="space-y-2">
          <div className="h-3 w-16 skeleton"></div>
          <div className="h-6 w-12 skeleton"></div>
        </div>
        <div className="space-y-2">
          <div className="h-3 w-10 skeleton"></div>
          <div className="h-6 w-14 skeleton"></div>
        </div>
      </div>
      <div className="flex gap-2">
        <div className="flex-1 h-9 skeleton"></div>
        <div className="flex-1 h-9 skeleton"></div>
      </div>
    </div>
  );
}

export function PageLoadingSkeleton() {
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="space-y-2">
        <div className="h-8 w-48 skeleton"></div>
        <div className="h-4 w-64 skeleton"></div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <CardSkeleton key={i} />
        ))}
      </div>

      {/* Content */}
      <div className="glass-card p-6">
        <div className="h-6 w-32 skeleton mb-4"></div>
        <TableSkeleton rows={5} />
      </div>
    </div>
  );
}

export function FormLoadingSkeleton() {
  return (
    <div className="space-y-6">
      {Array.from({ length: 3 }).map((_, i) => (
        <div key={i} className="glass-card p-6 space-y-4">
          <div className="h-6 w-40 skeleton"></div>
          <div className="space-y-2">
            <div className="h-4 w-24 skeleton"></div>
            <div className="h-10 w-full skeleton"></div>
          </div>
        </div>
      ))}
    </div>
  );
}