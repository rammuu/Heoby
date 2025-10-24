# API

API 클라이언트 및 공통 설정을 관리합니다.

## 예시
- `client.ts` - axios 인스턴스 설정
- `endpoints.ts` - API 엔드포인트 상수
- `interceptors.ts` - 요청/응답 인터셉터

```typescript
// client.ts 예시
import axios from 'axios';

export const apiClient = axios.create({
  baseURL: process.env.REACT_APP_API_URL,
  timeout: 10000,
});
```
