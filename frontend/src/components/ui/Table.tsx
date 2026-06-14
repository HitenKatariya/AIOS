interface Column<T> {
  key: string;
  header: string;
  render?: (item: T) => React.ReactNode;
  className?: string;
  mono?: boolean;
}

interface TableProps<T> {
  columns: Column<T>[];
  data: T[];
  onRowClick?: (item: T) => void;
}

export function Table<T extends Record<string, any>>({ columns, data, onRowClick }: TableProps<T>) {
  return (
    <div className="w-full overflow-x-auto">
      <table className="w-full border-collapse">
        <thead>
          <tr>
            {columns.map((col) => (
              <th
                key={col.key}
                className={`text-left text-[12px] font-medium uppercase tracking-[1px] text-text-muted px-4 py-[10px] ${col.className || ""}`}
              >
                {col.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.map((item, i) => (
            <tr
              key={i}
              onClick={() => onRowClick?.(item)}
              className={`border-t border-border-default ${onRowClick ? "cursor-pointer" : ""} hover:bg-bg-hover transition-colors duration-150`}
            >
              {columns.map((col) => (
                <td
                  key={col.key}
                  className={`px-4 py-[10px] text-[14px] text-text-primary ${col.mono ? "font-mono text-[13px]" : ""} ${col.className || ""}`}
                >
                  {col.render ? col.render(item) : item[col.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
