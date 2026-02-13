import React, { createContext, useContext, useState, useEffect } from 'react';
// import api from '../api/axios'; // Not used in Provider directly logic provided

interface User {
    username: string;
}

interface AuthContextType {
    user: User | null;
    login: (token: string, username: string) => void;
    logout: () => void;
    isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
    const [user, setUser] = useState<User | null>(null);
    const [isAuthenticated, setIsAuthenticated] = useState<boolean>(false);

    useEffect(() => {
        // Check for new token key
        let token = localStorage.getItem('token');
        const username = localStorage.getItem('username');

        // MIGRATION: Check for old 'access_token' key and migrate to 'token'
        if (!token) {
            const oldToken = localStorage.getItem('access_token');
            if (oldToken) {
                console.log('Migrating old access_token to token key');
                localStorage.setItem('token', oldToken);
                localStorage.removeItem('access_token'); // Clean up old key
                token = oldToken;
            }
        }

        if (token && username) {
            setUser({ username });
            setIsAuthenticated(true);
        }
    }, []);

    const login = (token: string, username: string) => {
        localStorage.setItem('token', token);
        localStorage.setItem('username', username);
        setUser({ username });
        setIsAuthenticated(true);
    };

    const logout = () => {
        localStorage.removeItem('token');
        localStorage.removeItem('username');
        setUser(null);
        setIsAuthenticated(false);
    };

    return (
        <AuthContext.Provider value={{ user, login, logout, isAuthenticated }}>
            {children}
        </AuthContext.Provider>
    );
};

export const useAuth = () => {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error('useAuth must be used within an AuthProvider');
    }
    return context;
};
