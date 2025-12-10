# TypeScript Features Used in This Project

## 10 Найважливіших TypeScript Фішок

### 1. **Interfaces (Інтерфейси)**
Інтерфейси використовуються для визначення структури об'єктів та типів даних.

**Приклад:**
```typescript
// types/auth.ts
export interface User {
  id: string;
  username: string;
  email: string;
}

export interface AuthContextType {
  user: User | null;
  token: string | null;
  login: (request: AuthRequest) => Promise<boolean>;
  register: (request: RegisterRequest) => Promise<boolean>;
  logout: () => void;
  isAuthenticated: boolean;
  loading: boolean;
}
```

**Файли:** `src/types/auth.ts`, `src/types/chat.ts`

---

### 2. **Optional Properties (Опціональні властивості)**
Властивості, які можуть бути відсутні, позначаються знаком `?`.

**Приклад:**
```typescript
// types/chat.ts
export interface Message {
  id: string;
  content: string;
  timestamp: string;
  sentimentScore?: number;  // Опціональна властивість
  recipient?: {              // Опціональний об'єкт
    id: string;
    username: string;
  };
}
```

**Файли:** `src/types/chat.ts`

---

### 3. **Union Types (Об'єднання типів)**
Дозволяє змінній мати один з кількох можливих типів.

**Приклад:**
```typescript
// types/chat.ts, contexts/ChatContext.tsx
connectionStatus: 'connected' | 'disconnected' | 'connecting';

// pages/ChatPage.tsx
const [activeView, setActiveView] = useState<'lobby' | 'room' | 'private' | 'participants'>('lobby');
```

**Файли:** `src/types/chat.ts`, `src/contexts/ChatContext.tsx`, `src/pages/ChatPage.tsx`

---

### 4. **Generic Types (Узагальнені типи)**
Використовуються для типізації функцій та класів, які працюють з різними типами.

**Приклад:**
```typescript
// services/api.ts
const response: AxiosResponse<AuthResponse> = await api.post('/api/auth/login', request);
const response: AxiosResponse<Message[]> = await api.get('/api/messages', { params });
```

**Файли:** `src/services/api.ts`

---

### 5. **Nullable Types (Типи, що можуть бути null)**
Типи, які можуть приймати значення `null` або `undefined`.

**Приклад:**
```typescript
// contexts/AuthContext.tsx
const [user, setUser] = useState<User | null>(null);
const [token, setToken] = useState<string | null>(null);

// components/chat/ChatRoom.tsx
const { currentRoom } = useChat(); // currentRoom може бути null
```

**Файли:** `src/contexts/AuthContext.tsx`, `src/contexts/ChatContext.tsx`

---

### 6. **Function Types (Типи функцій)**
Визначення типів для функцій, включаючи параметри та повертаємі значення.

**Приклад:**
```typescript
// types/auth.ts
export interface AuthContextType {
  login: (request: AuthRequest) => Promise<boolean>;
  register: (request: RegisterRequest) => Promise<boolean>;
  logout: () => void;
}

// services/signalr.ts
public onReceiveMessage(callback: (message: any) => void): void
```

**Файли:** `src/types/auth.ts`, `src/services/signalr.ts`

---

### 7. **React.FC (Function Component типи)**
Типізація React функціональних компонентів з TypeScript.

**Приклад:**
```typescript
// components/ProtectedRoute.tsx
interface ProtectedRouteProps {
  children: React.ReactNode;
}

export const ProtectedRoute: React.FC<ProtectedRouteProps> = ({ children }) => {
  // ...
};

// contexts/AuthContext.tsx
interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  // ...
};
```

**Файли:** `src/components/ProtectedRoute.tsx`, `src/contexts/AuthContext.tsx`, `src/contexts/ChatContext.tsx`

---

### 8. **React Event Types (Типи подій React)**
Типізація обробників подій у React компонентах.

**Приклад:**
```typescript
// components/auth/LoginForm.tsx
const handleSubmit = async (e: React.FormEvent) => {
  e.preventDefault();
  // ...
};

onChange={(e) => setEmail(e.target.value)}
// e автоматично має тип React.ChangeEvent<HTMLInputElement>
```

**Файли:** `src/components/auth/LoginForm.tsx`, `src/components/auth/RegisterForm.tsx`

---

### 9. **Type Guards (Охоронці типів)**
Перевірки, які дозволяють TypeScript звужувати типи.

**Приклад:**
```typescript
// contexts/AuthContext.tsx
export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context; // TypeScript знає, що context не undefined тут
};

// services/signalr.ts
if (this.connection && this.connection.state === signalR.HubConnectionState.Connected) {
  // TypeScript знає, що connection не null тут
  await this.connection.invoke('SendMessage', message, roomId);
}
```

**Файли:** `src/contexts/AuthContext.tsx`, `src/services/signalr.ts`

---

### 10. **Async/Await з Promise Types**
Типізація асинхронних функцій та Promise.

**Приклад:**
```typescript
// services/api.ts
async login(request: AuthRequest): Promise<AuthResponse> {
  const response: AxiosResponse<AuthResponse> = await api.post('/api/auth/login', request);
  return response.data;
}

// contexts/AuthContext.tsx
const login = async (request: AuthRequest): Promise<boolean> => {
  try {
    const response = await authService.login(request);
    // ...
    return true;
  } catch (error) {
    return false;
  }
};
```

**Файли:** `src/services/api.ts`, `src/contexts/AuthContext.tsx`, `src/contexts/ChatContext.tsx`

---

## Додаткові важливі фішки

### Record Type (Тип для об'єктів-словників)
```typescript
// contexts/ChatContext.tsx
const [privateChats, setPrivateChats] = useState<Record<string, PrivateChat>>({});
```

### Optional Chaining та Nullish Coalescing
```typescript
// contexts/ChatContext.tsx
const roomId = currentRoom?.id || 'general';
const otherUserId = newMessage.sender.id === user?.id ? newMessage.recipient?.id : newMessage.sender.id;
```

### Class з TypeScript
```typescript
// services/signalr.ts
export class SignalRService {
  private connection: signalR.HubConnection | null = null;
  private token: string | null = null;
  private joinedRooms: Set<string> = new Set();
}
```

---

## Висновок

Ці TypeScript фішки забезпечують:
- ✅ **Типобезпеку** - помилки виявляються на етапі компіляції
- ✅ **Автодоповнення** - IDE надає підказки під час написання коду
- ✅ **Рефакторинг** - безпечне перейменування та зміни
- ✅ **Документацію** - типи слугують як документація коду
- ✅ **Менше помилок** - багато помилок виявляються до запуску

