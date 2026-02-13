import React, { useState } from 'react';
import { Box, Button, Container, Typography, TextField, Stack, Alert, Paper } from '@mui/material';
import { useNavigate, useLocation } from 'react-router-dom';
import SecurityIcon from '@mui/icons-material/Security';
import LockIcon from '@mui/icons-material/Lock';
import PersonIcon from '@mui/icons-material/Person';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';

const AdminLogin: React.FC = () => {
    const navigate = useNavigate();
    const location = useLocation();
    const selectedAdmin = location.state?.selectedAdmin || '';
    const { login } = useAuth();

    const [username, setUsername] = useState(selectedAdmin);
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    const handleLogin = async (e: React.FormEvent) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            const response = await axios.post('http://localhost:8000/api/admin/login', {
                username,
                password
            });

            // Store admin data in localStorage
            localStorage.setItem('user_type', 'admin');
            localStorage.setItem('admin_id', response.data.admin_id);

            // CRITICAL: Call AuthContext login() to set isAuthenticated = true
            login(response.data.access_token, response.data.username);

            // Navigate to admin dashboard
            navigate('/admin-dashboard');
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Invalid credentials');
        } finally {
            setLoading(false);
        }
    };

    return (
        <Box sx={{
            minHeight: '100vh',
            bgcolor: '#0f172a',
            color: 'white',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            position: 'relative',
            overflow: 'hidden'
        }}>
            {/* Background Grid */}
            <Box sx={{
                position: 'absolute',
                top: 0,
                left: 0,
                right: 0,
                bottom: 0,
                backgroundImage: `linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px)`,
                backgroundSize: '50px 50px',
                pointerEvents: 'none',
                opacity: 0.5,
                zIndex: 0
            }} />

            <Container maxWidth="sm" sx={{ position: 'relative', zIndex: 1 }}>
                {/* Logo */}
                <Stack direction="row" alignItems="center" spacing={2} justifyContent="center" mb={6}>
                    <SecurityIcon sx={{ fontSize: 48, color: '#3b82f6' }} />
                    <Typography variant="h3" fontWeight={800} sx={{
                        background: 'linear-gradient(to right, #60a5fa, #3b82f6)',
                        backgroundClip: 'text',
                        textFillColor: 'transparent'
                    }}>
                        STEELFLOW
                    </Typography>
                </Stack>

                <Paper sx={{
                    p: 5,
                    bgcolor: 'rgba(255,255,255,0.05)',
                    backdropFilter: 'blur(10px)',
                    border: '1px solid rgba(255,255,255,0.1)',
                    borderRadius: 4,
                    boxShadow: '0 20px 40px rgba(0,0,0,0.3)'
                }}>
                    <Typography variant="h4" align="center" fontWeight={700} mb={1} color="white">
                        Admin Login
                    </Typography>
                    <Typography variant="body2" align="center" sx={{ color: '#94a3b8', mb: 4 }}>
                        Enter your credentials to access the admin dashboard
                    </Typography>

                    {error && (
                        <Alert severity="error" sx={{ mb: 3, bgcolor: 'rgba(239,68,68,0.1)', color: '#ef4444' }}>
                            {error}
                        </Alert>
                    )}

                    <form onSubmit={handleLogin}>
                        <Stack spacing={3}>
                            <Box>
                                <Typography variant="body2" sx={{ mb: 1, color: '#94a3b8', fontWeight: 600 }}>
                                    Username
                                </Typography>
                                <TextField
                                    fullWidth
                                    value={username}
                                    onChange={(e) => setUsername(e.target.value)}
                                    placeholder="Enter your username"
                                    required
                                    InputProps={{
                                        startAdornment: <PersonIcon sx={{ mr: 1, color: '#94a3b8' }} />
                                    }}
                                    sx={{
                                        '& .MuiOutlinedInput-root': {
                                            bgcolor: 'rgba(255,255,255,0.05)',
                                            color: 'white',
                                            borderRadius: 2,
                                            '& fieldset': {
                                                borderColor: 'rgba(255,255,255,0.1)'
                                            },
                                            '&:hover fieldset': {
                                                borderColor: 'rgba(59,130,246,0.5)'
                                            },
                                            '&.Mui-focused fieldset': {
                                                borderColor: '#3b82f6'
                                            }
                                        },
                                        '& .MuiInputBase-input::placeholder': {
                                            color: '#64748b',
                                            opacity: 1
                                        }
                                    }}
                                />
                            </Box>

                            <Box>
                                <Typography variant="body2" sx={{ mb: 1, color: '#94a3b8', fontWeight: 600 }}>
                                    Password
                                </Typography>
                                <TextField
                                    fullWidth
                                    type="password"
                                    value={password}
                                    onChange={(e) => setPassword(e.target.value)}
                                    placeholder="Enter your password"
                                    required
                                    InputProps={{
                                        startAdornment: <LockIcon sx={{ mr: 1, color: '#94a3b8' }} />
                                    }}
                                    sx={{
                                        '& .MuiOutlinedInput-root': {
                                            bgcolor: 'rgba(255,255,255,0.05)',
                                            color: 'white',
                                            borderRadius: 2,
                                            '& fieldset': {
                                                borderColor: 'rgba(255,255,255,0.1)'
                                            },
                                            '&:hover fieldset': {
                                                borderColor: 'rgba(59,130,246,0.5)'
                                            },
                                            '&.Mui-focused fieldset': {
                                                borderColor: '#3b82f6'
                                            }
                                        },
                                        '& .MuiInputBase-input::placeholder': {
                                            color: '#64748b',
                                            opacity: 1
                                        }
                                    }}
                                />
                            </Box>

                            <Button
                                type="submit"
                                variant="contained"
                                fullWidth
                                disabled={loading}
                                sx={{
                                    py: 1.5,
                                    bgcolor: '#2563eb',
                                    '&:hover': { bgcolor: '#1d4ed8' },
                                    borderRadius: 2,
                                    fontWeight: 700,
                                    fontSize: '1rem',
                                    textTransform: 'none',
                                    boxShadow: '0 4px 20px rgba(37,99,235,0.4)'
                                }}
                            >
                                {loading ? 'Logging in...' : 'Login'}
                            </Button>
                        </Stack>
                    </form>

                    <Box sx={{ textAlign: 'center', mt: 3 }}>
                        <Button
                            variant="text"
                            onClick={() => navigate('/admin-selection')}
                            sx={{
                                color: '#94a3b8',
                                '&:hover': { color: 'white' },
                                textTransform: 'none'
                            }}
                        >
                            ← Back to Admin Selection
                        </Button>
                    </Box>
                </Paper>
            </Container>
        </Box>
    );
};

export default AdminLogin;
