import { BaseLayout } from "../shared/components/Layout/BaseLayout";

export function ProfilePage() {
  return (
    <BaseLayout>
      <div className="flex flex-col items-center mt-10 lg:flex-row lg:items-start lg:gap-10">
        <CircleAvatar />
        <h2 className="mt-6 text-2xl font-bold">홍길동</h2>
        <h2 className="mt-6 text-2xl font-bold">@@ 마을</h2>
      </div>
    </BaseLayout>
  );
}

function CircleAvatar() {
  return (
    <div className="w-48 h-48 rounded-full overflow-hidden border-4 border-white shadow-md">
      <img
        src="https://cdn.ulsanpress.net/news/photo/202304/502631_202278_551.jpg"
        alt=""
        className="w-full h-full object-cover"
      />
    </div>
  );
}
