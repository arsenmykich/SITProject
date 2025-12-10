# CSS Features Used in This Project

## 10 Найважливіших CSS Фішок

### 1. **Flexbox Layout (Flexbox)**
Flexbox використовується для створення гнучких та адаптивних макетів.

**Приклад:**
```css
/* StyledComponents.tsx */
export const ChatContainer = styled.div`
  display: flex;
  height: 100vh;
  width: 100%;
  
  @media (max-width: 768px) {
    flex-direction: column;
  }
`;

export const InputGroup = styled.div`
  display: flex;
  gap: 12px;
  align-items: center;
`;

export const MessagesContainer = styled.div`
  flex: 1;
  min-height: 0;
`;
```

**Файли:** `src/components/styled/StyledComponents.tsx`, `src/pages/ChatPage.tsx`

---

### 2. **CSS Grid**
CSS Grid використовується для створення двовимірних макетів.

**Приклад:**
```css
/* components/chat/ChatLobby.tsx */
const RoomGrid = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 30px;
  
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
`;
```

**Файли:** `src/components/chat/ChatLobby.tsx`

---

### 3. **CSS Gradients (Лінійні градієнти)**
Градієнти створюють плавні переходи між кольорами.

**Приклад:**
```css
/* StyledComponents.tsx */
export const Button = styled.button`
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  
  &:hover {
    box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
  }
`;

export const Title = styled.h1`
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
`;
```

**Файли:** `src/components/styled/StyledComponents.tsx`

---

### 4. **CSS Transitions (Переходи)**
Плавні анімації при зміні властивостей елементів.

**Приклад:**
```css
/* StyledComponents.tsx */
export const Button = styled.button`
  transition: all 0.2s;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
  }
`;

/* ChatLobby.tsx */
const RoomCard = styled.div`
  transition: transform 0.2s, box-shadow 0.2s;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  }
`;
```

**Файли:** `src/components/styled/StyledComponents.tsx`, `src/components/chat/ChatLobby.tsx`

---

### 5. **Custom Scrollbar (Кастомний скролбар)**
Стилізація скролбара для кращого UX.

**Приклад:**
```css
/* StyledComponents.tsx */
export const MessagesContainer = styled.div`
  overflow-y: auto;
  
  &::-webkit-scrollbar {
    width: 6px;
  }
  
  &::-webkit-scrollbar-track {
    background: #f1f1f1;
  }
  
  &::-webkit-scrollbar-thumb {
    background: #c1c1c1;
    border-radius: 3px;
  }
`;
```

**Файли:** `src/components/styled/StyledComponents.tsx`, `src/components/chat/ChatLobby.tsx`

---

### 6. **Pseudo-elements та Pseudo-classes (Псевдоелементи та псевдокласи)**
Стилізація станів та додавання декоративних елементів.

**Приклад:**
```css
/* StyledComponents.tsx */
export const ConnectionStatus = styled.div`
  &::before {
    content: '';
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: ${props => {
      switch (props.status) {
        case 'connected': return '#10b981';
        case 'connecting': return '#f59e0b';
        default: return '#ef4444';
      }
    }};
  }
`;

export const Input = styled.input`
  &:focus {
    outline: none;
    border-color: #667eea;
  }
  
  &::placeholder {
    color: #9ca3af;
  }
  
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
`;
```

**Файли:** `src/components/styled/StyledComponents.tsx`

---

### 7. **CSS Animations (Анімації)**
Створення анімацій для інтерактивних елементів.

**Приклад:**
```css
/* StyledComponents.tsx */
export const ConnectionStatus = styled.div`
  &::before {
    ${props => props.status === 'connecting' && 'animation: pulse 2s infinite;'}
  }
  
  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
  }
`;
```

**Файли:** `src/components/styled/StyledComponents.tsx`

---

### 8. **Media Queries (Адаптивність)**
Адаптивний дизайн для різних розмірів екранів.

**Приклад:**
```css
/* StyledComponents.tsx */
export const ChatContainer = styled.div`
  display: flex;
  height: 100vh;
  
  @media (max-width: 768px) {
    flex-direction: column;
  }
`;

/* ChatLobby.tsx */
const RoomGrid = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr;
  
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
`;
```

**Файли:** `src/components/styled/StyledComponents.tsx`, `src/components/chat/ChatLobby.tsx`

---

### 9. **Box Shadow (Тіні)**
Додавання глибини та об'ємності елементам.

**Приклад:**
```css
/* StyledComponents.tsx */
export const Card = styled.div`
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
`;

export const ChatHeader = styled.div`
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
`;

export const MessageInput = styled.div`
  box-shadow: 0 -2px 4px rgba(0, 0, 0, 0.1);
`;

/* ChatLobby.tsx */
const Header = styled.h1`
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
`;
```

**Файли:** `src/components/styled/StyledComponents.tsx`, `src/components/chat/ChatLobby.tsx`

---

### 10. **Conditional Styling (Умовна стилізація)**
Стилізація на основі props або стану компонента.

**Приклад:**
```css
/* StyledComponents.tsx */
export const MessageBubble = styled.div<{ isOwn?: boolean }>`
  margin-left: ${props => props.isOwn ? 'auto' : '0'};
  margin-right: ${props => props.isOwn ? '0' : 'auto'};
  
  .message-content {
    background: ${props => props.isOwn 
      ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' 
      : '#f3f4f6'};
    color: ${props => props.isOwn ? 'white' : '#374151'};
  }
`;

export const Button = styled.button<{ variant?: 'primary' | 'secondary' | 'danger' }>`
  ${props => {
    switch (props.variant) {
      case 'secondary':
        return `
          background: #f3f4f6;
          color: #374151;
        `;
      case 'danger':
        return `
          background: #ef4444;
          color: white;
        `;
      default:
        return `
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
        `;
    }
  }}
`;
```

**Файли:** `src/components/styled/StyledComponents.tsx`

---

## Додаткові важливі фішки

### Sticky Positioning
```css
/* ChatLobby.tsx */
const Header = styled.h1`
  position: sticky;
  top: 0;
  z-index: 100;
`;
```

### Calc() Function
```css
/* StyledComponents.tsx */
export const ChatArea = styled(Card)`
  height: calc(100vh - 42px);
`;
```

### Component Inheritance (Наслідування)
```css
/* StyledComponents.tsx */
export const AuthCard = styled(Card)`
  max-width: 400px;
  margin: 100px auto;
`;

export const ChatArea = styled(Card)`
  display: flex;
  flex-direction: column;
`;
```

### Border Radius
```css
export const Card = styled.div`
  border-radius: 12px;
`;

export const MessageBubble = styled.div`
  .message-content {
    border-radius: 16px;
  }
`;
```

---

## Висновок

Ці CSS фішки забезпечують:
- ✅ **Сучасний дизайн** - градієнти, тіні, анімації
- ✅ **Адаптивність** - працює на всіх пристроях
- ✅ **Гнучкість** - Flexbox та Grid для складних макетів
- ✅ **UX** - плавні переходи та інтерактивність
- ✅ **Читабельність** - кастомні скролбари та стилізація
- ✅ **Динамічність** - умовна стилізація на основі стану

