import { initializeApp } from "firebase/app";
import { getAuth } from "firebase/auth";

const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY || "AIzaSyCnk96pBA_Eid5O3DOcwiAQeKt9NCc4cXg",
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN || "ageis-eye.firebaseapp.com",
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID || "ageis-eye",
  storageBucket: import.meta.env.VITE_FIREBASE_STORAGE_BUCKET || "ageis-eye.firebasestorage.app",
  messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID || "981102790602",
  appId: import.meta.env.VITE_FIREBASE_APP_ID || "1:981102790602:web:edc13e4125ef700a767133",
  measurementId: import.meta.env.VITE_FIREBASE_MEASUREMENT_ID || "G-3BWECESY0M",
};

const app = initializeApp(firebaseConfig);

export const auth = getAuth(app);
export default app;