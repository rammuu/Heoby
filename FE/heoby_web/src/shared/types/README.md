# Shared Types

프로젝트 전역에서 사용되는 TypeScript 타입 정의를 관리합니다.

## 예시
- `common.ts` - 공통 타입 정의
- `api.ts` - API 응답 타입
- `models.ts` - 도메인 모델 타입

```typescript
// common.ts 예시
export type ID = string | number;
export type Nullable<T> = T | null;
export type Optional<T> = T | undefined;
```
