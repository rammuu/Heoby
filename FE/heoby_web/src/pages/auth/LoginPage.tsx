import { useLogin } from "@/features/auth/hooks/useAuth";
import { useState, type FormEvent } from "react";
import { showErrorToast, showSuccessToast } from "@/shared/lib/toast";
import { Link, useNavigate } from "react-router-dom";
import { BaseBox } from "../../shared/components/Box/BaseBox";
import { BaseLayout } from "../../shared/components/Layout/BaseLayout";

export const LoginPage = () => {
  const navigate = useNavigate();
  const { mutate: login, isPending: isLoading } = useLogin();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();

    login(
      { email, password },
      {
        onSuccess: () => {
          showSuccessToast("로그인 성공!");
          navigate("/");
        },
        onError: (error) => {
          showErrorToast(error.message || "로그인에 실패했습니다.");
        },
      }
    );
  };

  return (
    <BaseLayout>
      <div className="flex items-center justify-center min-h-[calc(100svh-56px-72px)] lg:min-h-[calc(100svh-56px)]">
        <div className="w-full max-w-md">
          <BaseBox title="로그인">
            <form
              className="w-full px-6 py-6 space-y-6"
              onSubmit={handleSubmit}
            >
              <div className="space-y-4 w-full">
                <div>
                  <label
                    htmlFor="email"
                    className="block text-sm font-medium text-gray-700"
                  >
                    아이디
                  </label>
                  <input
                    id="email"
                    name="email"
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md 
                    shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500
                    placeholder:text-gray-400"
                    placeholder="아이디를 입력하세요"
                  />
                </div>

                <div>
                  <label
                    htmlFor="password"
                    className="block text-sm font-medium text-gray-700"
                  >
                    비밀번호
                  </label>
                  <input
                    id="password"
                    name="password"
                    type="password"
                    required
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    className="
                      mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm
                      focus:outline-none focus:ring-blue-500 focus:border-blue-500
                      placeholder:text-gray-400 placeholder:opacity-80
                    "
                    placeholder="••••••••"
                  />
                </div>
              </div>

              <div>
                <button
                  type="submit"
                  disabled={isLoading}
                  className="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:bg-gray-400 disabled:cursor-not-allowed"
                >
                  {isLoading ? "로그인 중..." : "로그인"}
                </button>
              </div>

              <div className="text-center text-sm text-gray-600">
                아직 계정이 없으신가요?{" "}
                <Link
                  to="/signup"
                  className="font-medium text-blue-600 hover:text-blue-500"
                >
                  회원가입
                </Link>
              </div>
            </form>
          </BaseBox>
        </div>
      </div>
    </BaseLayout>
  );
};
