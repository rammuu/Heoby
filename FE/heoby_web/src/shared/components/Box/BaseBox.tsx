interface BaseBoxProps {
  title: string;
  children: React.ReactNode;
  contentClassName?: string;
}

export function BaseBox({ title, children, contentClassName }: BaseBoxProps) {
  return (
    <div className="rounded-3xl bg-white shadow-md w-full h-full flex flex-col overflow-hidden min-h-0">
      <div className="text-xl font-semibold bg-[#F7F4ED] mt-6">
        <div className="p-3">{title}</div>
      </div>
      <div
        className={`flex-1 flex min-h-0 ${
          contentClassName ?? "items-center justify-center"
        }`}
      >
        {children}
      </div>
    </div>
  );
}
