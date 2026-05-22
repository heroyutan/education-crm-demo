import { createApp } from 'vue';
import {
  BookOpen,
  GraduationCap,
  LogOut,
  Plus,
  RefreshCcw,
  Search,
  Trash2,
  UserRound,
  UsersRound,
} from 'lucide-vue-next';
import App from './App.vue';
import './style.css';

const app = createApp(App);
app.component('BookOpen', BookOpen);
app.component('GraduationCap', GraduationCap);
app.component('LogOut', LogOut);
app.component('Plus', Plus);
app.component('RefreshCcw', RefreshCcw);
app.component('Search', Search);
app.component('Trash2', Trash2);
app.component('UserRound', UserRound);
app.component('UsersRound', UsersRound);
app.mount('#app');

