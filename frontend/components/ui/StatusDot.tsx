interface StatusDotProps {
  status: 'active' | 'idle' | 'error';
  label?: string;
  className?: string;
}

export function StatusDot({ status, label, className = '' }: StatusDotProps) {
  const dotClass = {
    active: 'status-dot-green',
    idle: 'status-dot-yellow',
    error: 'status-dot-red'
  }[status];
  
  const textClass = {
    active: 'text-green-400',
    idle: 'text-yellow-400',
    error: 'text-red-400'
  }[status];
  
  return (
    <span className={`inline-flex items-center gap-2 ${className}`}>
      <span className={dotClass}></span>
      {label && <span className={`text-xs font-medium ${textClass}`}>{label}</span>}
    </span>
  );
}