# Pages

실제 라우팅되는 페이지 컴포넌트를 관리합니다.

페이지는 features의 컴포넌트들을 조합하여 구성합니다.

## 예시
```typescript
// LoginPage.tsx
import { LoginForm } from '@/features/auth';
import { Layout } from '@/shared/components/Layout';

export const LoginPage = () => {
  return (
    <Layout>
      <h1>로그인</h1>
      <LoginForm />
    </Layout>
  );
};
```

## 페이지 예시
- `LoginPage.tsx` - 로그인 페이지
- `SignupPage.tsx` - 회원가입 페이지
- `DashboardPage.tsx` - 대시보드 페이지
- `ProfilePage.tsx` - 프로필 페이지
