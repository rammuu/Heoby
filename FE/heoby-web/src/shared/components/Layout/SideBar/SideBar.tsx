export function SideBar() {
  return (
    <div className="w-64 h-screen bg-sidebar text-white p-4">
      <h2 className="text-2xl font-bold mb-6">허비</h2>
      <ul>
        <li className="mb-4 hover:bg-gray-700 p-2 rounded">대시보드</li>
        <li className="mb-4 hover:bg-gray-700 p-2 rounded">프로필</li>
        <li className="mb-4 hover:bg-gray-700 p-2 rounded">설정</li>
        <li className="mb-4 hover:bg-gray-700 p-2 rounded">로그아웃</li>
      </ul>
    </div>
  );
}
