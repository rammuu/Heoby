export type BoxType = "type1" | "type2";

// interface BoxProps {
//   type: BoxType;
//   title: string;
//   children: React.ReactNode;
// }

export function Box() {
  return (
    <div className="rounded-4xl bg-white shadow-md py-4 aspect-square">
      <div className="text-xl font-semibold  bg-[#F7F4ED]">
        <h3 className="p-3 m-3">박스 타이틀</h3>
      </div>
      <p className="text-[#000000] m-3 px-3">박스 내용이 여기에 들어갑니다.</p>
    </div>
  );
}

// function BoxDefault() {}

// function BoxSecondary() {}
