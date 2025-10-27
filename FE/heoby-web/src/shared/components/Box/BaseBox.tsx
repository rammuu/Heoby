interface BaseBoxProps {
  title: string;
  children: React.ReactNode;
}

export function BaseBox({ title, children }: BaseBoxProps) {
  return (
    <div className="rounded-4xl bg-white shadow-md py-4 w-full h-full">
      <div className="text-xl font-semibold  bg-[#F7F4ED]">
        <h3 className="p-3 m-3">{title}</h3>
      </div>
      {children}
    </div>
  );
}
