interface TableBoxProps {
  title: string;
  head: React.ReactNode;
  body: React.ReactNode;
}

export function TableBox({ title, head, body }: TableBoxProps) {
  return (
    <div className="rounded-3xl bg-white shadow-md h-full flex flex-col overflow-hidden">
      <h3 className="text-xl font-semibold p-3 m-3">{title}</h3>
      <div className="flex-1 overflow-auto">
        <table className="w-full table-fixed border-none">
          <thead className="text-xl font-semibold bg-[#F7F4ED]">{head}</thead>
          <tbody>{body}</tbody>
        </table>
      </div>
    </div>
  );
}
