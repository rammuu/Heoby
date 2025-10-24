# Features

기능별로 구분된 모듈들을 관리합니다. (Feature-based Architecture)

각 기능은 독립적인 폴더로 관리하며, 해당 기능에 필요한 모든 것을 포함합니다.

## 구조 예시
```
features/
├── auth/
│   ├── components/       # 인증 관련 컴포넌트
│   ├── hooks/           # 인증 관련 훅
│   ├── api/             # 인증 API
│   ├── types/           # 인증 타입
│   └── index.ts         # export 관리
├── user/
│   ├── components/
│   ├── hooks/
│   └── ...
└── product/
    ├── components/
    ├── hooks/
    └── ...
```

## 예시
- `auth/` - 로그인, 회원가입, 인증 관련
- `user/` - 사용자 프로필, 설정 관련
- `dashboard/` - 대시보드 관련
