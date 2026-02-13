import React, { useState, useEffect } from 'react';
import { Box, TextField, Button, Typography, Alert, InputAdornment, Stack, Paper } from '@mui/material';
import { useAuth } from '../context/AuthContext';
import { useNavigate, useLocation } from 'react-router-dom';
import PersonOutlineIcon from '@mui/icons-material/PersonOutline';
import LockOutlinedIcon from '@mui/icons-material/LockOutlined';
import EmailOutlinedIcon from '@mui/icons-material/EmailOutlined';
import BadgeOutlinedIcon from '@mui/icons-material/BadgeOutlined';
import ArrowForwardIcon from '@mui/icons-material/ArrowForward';
import HomeIcon from '@mui/icons-material/Home';
import steelBg from '../assets/steel-login-bg.jpg';

const Login = () => {
    const [isRegister, setIsRegister] = useState(false);
    const [username, setUsername] = useState('');
    const [fullName, setFullName] = useState('');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [error, setError] = useState('');

    const { login } = useAuth();
    const navigate = useNavigate();
    const location = useLocation();

    // Check for "isRegister" state passed from Landing page
    useEffect(() => {
        if (location.state && location.state.isRegister) {
            setIsRegister(true);
        }
    }, [location]);

    const [activeSlide, setActiveSlide] = useState(0);

    const slides = [
        {
            title: "SteelFlow",
            subtitle: "Advanced Steel Drawing Workflow Automation & Management"
        },
        {
            title: "Automated Extraction",
            subtitle: "Intelligent parsing of PDF and DXF drawings for seamless data integration."
        },
        {
            title: "Project Insights",
            subtitle: "Real-time dashboards and analytics to track your project's progress."
        }
    ];

    useEffect(() => {
        const interval = setInterval(() => {
            setActiveSlide((prev) => (prev + 1) % slides.length);
        }, 5000);
        return () => clearInterval(interval);
    }, []);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError('');

        if (isRegister) {
            // Mock Registration Logic
            if (!username || !email || !password) {
                setError('Please fill in all fields.');
                return;
            }
            if (password !== confirmPassword) {
                setError('Passwords do not match.');
                return;
            }
            // In a real app, call register API here
            // For now, just switch to login or auto-login
            login('mock-jwt-token', username);
            navigate('/dashboard');
        } else {
            // Login Logic - Try MongoDB user authentication first, then fallback to admin
            try {
                // Try user login from MongoDB
                const userResponse = await fetch('http://localhost:8000/api/user/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ username, password })
                });

                if (userResponse.ok) {
                    const userData = await userResponse.json();
                    // Store user-specific data
                    localStorage.setItem('user_type', 'user');
                    localStorage.setItem('user_id', userData.user_id);

                    // Set auth state (handles token + username in localStorage)
                    login(userData.access_token, userData.username);
                    navigate('/dashboard');
                    return;
                }

                // If user login fails, try admin login
                const adminResponse = await fetch('http://localhost:8000/api/admin/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ username, password })
                });

                if (adminResponse.ok) {
                    const adminData = await adminResponse.json();
                    // Store admin-specific data
                    localStorage.setItem('user_type', 'admin');
                    localStorage.setItem('admin_id', adminData.admin_id);

                    // Set auth state (handles token + username in localStorage)
                    login(adminData.access_token, adminData.username);
                    navigate('/dashboard');
                    return;
                }

                // If both fail, check for legacy admin credentials
                if (username === 'admin' && password === 'admin') {
                    login('mock-jwt-token', username);
                    navigate('/dashboard');
                } else {
                    setError('Invalid credentials. Please check your username and password.');
                }
            } catch (err) {
                console.error('Login error:', err);
                setError('Login failed. Please try again.');
            }
        }
    };

    const toggleMode = () => {
        setIsRegister(!isRegister);
        setError('');
        // Clear fields if desired
    };

    return (
        <Box sx={{
            minHeight: '100vh',
            display: 'flex',
            bgcolor: '#0f172a',
            color: 'white',
            overflow: 'hidden'
        }}>
            {/* Background Tech Mesh */}
            <Box sx={{
                position: 'absolute', top: 0, left: 0, right: 0, bottom: 0,
                backgroundImage: `linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px)`,
                backgroundSize: '50px 50px',
                pointerEvents: 'none', opacity: 0.5, zIndex: 0
            }} />

            {/* Left Side - Visual/Branding */}
            <Box sx={{
                flex: 1.2,
                display: { xs: 'none', md: 'flex' },
                flexDirection: 'column',
                justifyContent: 'center',
                alignItems: 'center',
                p: 8,
                position: 'relative',
                zIndex: 1
            }}>
                <Box sx={{
                    position: 'absolute', top: 20, left: 20, bottom: 20, right: 0,
                    borderRadius: 6, overflow: 'hidden',
                    boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.5)',
                    border: '1px solid rgba(255, 255, 255, 0.1)',
                }}>
                    <img
                        src={steelBg}
                        alt="Steel Structure"
                        style={{
                            width: '100%', height: '100%',
                            objectFit: 'cover',
                            filter: 'brightness(0.7) contrast(1.1)'
                        }}
                    />
                    <Box sx={{
                        position: 'absolute', top: 0, left: 0, right: 0, bottom: 0,
                        background: 'linear-gradient(to bottom right, rgba(15, 23, 42, 0.8), rgba(37, 99, 235, 0.2))',
                    }} />

                    <Box sx={{
                        position: 'absolute', bottom: 0, left: 0, right: 0, p: 6,
                        background: 'linear-gradient(to top, rgba(15, 23, 42, 0.95), transparent)'
                    }}>
                        <Box sx={{ minHeight: 180 }}>
                            {slides.map((slide, index) => (
                                <Box key={index} sx={{ display: activeSlide === index ? 'block' : 'none', animation: 'fadeIn 0.8s ease-out' }}>
                                    <Typography variant="h2" fontWeight={800} sx={{
                                        mb: 2, fontSize: '2.5rem', lineHeight: 1.1,
                                        background: 'linear-gradient(to right bottom, #ffffff, #94a3b8)',
                                        backgroundClip: 'text', textFillColor: 'transparent',
                                        filter: 'drop-shadow(0px 2px 10px rgba(0,0,0,0.3))'
                                    }}>
                                        {slide.title}
                                    </Typography>
                                    <Typography variant="h6" sx={{ fontWeight: 400, color: '#cbd5e1', lineHeight: 1.6, maxWidth: '90%' }}>
                                        {slide.subtitle}
                                    </Typography>
                                </Box>
                            ))}
                        </Box>
                        <Box sx={{ display: 'flex', gap: 1, mt: 4 }}>
                            {slides.map((_, i) => (
                                <Box key={i} onClick={() => setActiveSlide(i)} sx={{
                                    height: 4, width: activeSlide === i ? 32 : 8, borderRadius: 4,
                                    bgcolor: activeSlide === i ? '#3b82f6' : 'rgba(255,255,255,0.2)',
                                    transition: 'all 0.4s cubic-bezier(0.4, 0, 0.2, 1)', cursor: 'pointer',
                                }} />
                            ))}
                        </Box>
                    </Box>
                </Box>
            </Box>

            {/* Right Side - Login/Register Form */}
            <Box sx={{
                flex: 1, display: 'flex', flexDirection: 'column',
                justifyContent: 'center', alignItems: 'center',
                p: { xs: 4, md: 8 }, position: 'relative', zIndex: 2
            }}>
                <Box sx={{ position: 'absolute', top: 32, right: 32 }}>
                    <Button
                        startIcon={<HomeIcon />}
                        onClick={() => navigate('/')}
                        sx={{ color: '#94a3b8', '&:hover': { color: 'white', bgcolor: 'rgba(255,255,255,0.05)' } }}
                    >
                        Home
                    </Button>
                </Box>

                <Paper elevation={0} sx={{
                    width: '100%', maxWidth: 450, p: 5, borderRadius: 4,
                    bgcolor: 'rgba(30, 41, 59, 0.4)', backdropFilter: 'blur(20px)',
                    border: '1px solid rgba(255, 255, 255, 0.08)',
                    boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.5)'
                }}>
                    <Box sx={{ mb: 4, textAlign: 'center' }}>
                        <Box sx={{
                            width: 64, height: 64, borderRadius: 3,
                            background: 'linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%)',
                            display: 'flex', alignItems: 'center', justifyContent: 'center',
                            mb: 3, mx: 'auto', boxShadow: '0 10px 25px -5px rgba(59, 130, 246, 0.5)'
                        }}>
                            {isRegister ? <BadgeOutlinedIcon sx={{ color: 'white', fontSize: 32 }} /> : <LockOutlinedIcon sx={{ color: 'white', fontSize: 32 }} />}
                        </Box>
                        <Typography variant="h4" fontWeight={800} sx={{
                            mb: 1,
                            background: 'linear-gradient(to right bottom, #ffffff, #94a3b8)',
                            backgroundClip: 'text', textFillColor: 'transparent',
                        }}>
                            {isRegister ? 'Create Account' : 'Welcome Back'}
                        </Typography>
                        <Typography variant="body1" sx={{ color: '#94a3b8' }}>
                            {isRegister ? 'Join SteelFlow to manage your projects.' : 'Enter your credentials to access the workspace.'}
                        </Typography>
                    </Box>

                    {error && (
                        <Alert severity="error" variant="filled" sx={{
                            mb: 3, borderRadius: 2, bgcolor: 'rgba(239, 68, 68, 0.1)',
                            color: '#fca5a5', border: '1px solid rgba(239, 68, 68, 0.2)',
                            '& .MuiAlert-icon': { color: '#fca5a5' }
                        }}>
                            {error}
                        </Alert>
                    )}

                    <form onSubmit={handleSubmit}>
                        <Stack spacing={2.5}>
                            {isRegister && (
                                <Box>
                                    <TextField
                                        fullWidth variant="outlined" placeholder="Full Name"
                                        value={fullName} onChange={(e) => setFullName(e.target.value)}
                                        InputProps={{
                                            startAdornment: (<InputAdornment position="start"><BadgeOutlinedIcon sx={{ color: '#64748b' }} /></InputAdornment>),
                                        }}
                                        sx={inptStyle}
                                    />
                                </Box>
                            )}

                            <Box>
                                <TextField
                                    fullWidth variant="outlined" placeholder="Username"
                                    value={username} onChange={(e) => setUsername(e.target.value)}
                                    InputProps={{
                                        startAdornment: (<InputAdornment position="start"><PersonOutlineIcon sx={{ color: '#64748b' }} /></InputAdornment>),
                                    }}
                                    sx={inptStyle}
                                />
                            </Box>

                            {isRegister && (
                                <Box>
                                    <TextField
                                        fullWidth variant="outlined" placeholder="Email Address"
                                        value={email} onChange={(e) => setEmail(e.target.value)}
                                        InputProps={{
                                            startAdornment: (<InputAdornment position="start"><EmailOutlinedIcon sx={{ color: '#64748b' }} /></InputAdornment>),
                                        }}
                                        sx={inptStyle}
                                    />
                                </Box>
                            )}

                            <Box>
                                <TextField
                                    fullWidth type="password" variant="outlined" placeholder="Password"
                                    value={password} onChange={(e) => setPassword(e.target.value)}
                                    InputProps={{
                                        startAdornment: (<InputAdornment position="start"><LockOutlinedIcon sx={{ color: '#64748b' }} /></InputAdornment>),
                                    }}
                                    sx={inptStyle}
                                />
                            </Box>

                            {isRegister && (
                                <Box>
                                    <TextField
                                        fullWidth type="password" variant="outlined" placeholder="Confirm Password"
                                        value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)}
                                        InputProps={{
                                            startAdornment: (<InputAdornment position="start"><LockOutlinedIcon sx={{ color: '#64748b' }} /></InputAdornment>),
                                        }}
                                        sx={inptStyle}
                                    />
                                </Box>
                            )}

                            <Button
                                fullWidth type="submit" variant="contained" size="large"
                                endIcon={<ArrowForwardIcon />}
                                sx={{
                                    mt: 1, py: 2, fontSize: '1rem', borderRadius: 2.5,
                                    fontWeight: 700, letterSpacing: '0.02em',
                                    background: 'linear-gradient(to right, #2563eb, #3b82f6)',
                                    boxShadow: '0 4px 20px rgba(37, 99, 235, 0.4)', textTransform: 'none',
                                    '&:hover': {
                                        background: 'linear-gradient(to right, #1e40af, #2563eb)',
                                        transform: 'translateY(-2px)', boxShadow: '0 8px 25px rgba(37, 99, 235, 0.5)'
                                    }
                                }}
                            >
                                {isRegister ? 'Sign Up' : 'Sign In'}
                            </Button>
                        </Stack>
                    </form>

                    <Box sx={{ mt: 4, textAlign: 'center', pt: 3, borderTop: '1px solid rgba(255,255,255,0.08)' }}>
                        <Typography variant="body2" sx={{ color: '#64748b' }}>
                            {isRegister ? 'Already have an account?' : "Don't have an account?"}
                        </Typography>
                        <Button
                            variant="text" size="small"
                            onClick={toggleMode}
                            sx={{
                                color: '#60a5fa', mt: 0.5, fontWeight: 600,
                                '&:hover': { bgcolor: 'rgba(59, 130, 246, 0.1)' }
                            }}
                        >
                            {isRegister ? 'Sign In' : 'Create Account'}
                        </Button>
                    </Box>
                </Paper>
            </Box>
        </Box>
    );
};

const inptStyle = {
    '& .MuiOutlinedInput-root': {
        borderRadius: 2.5, height: 56,
        bgcolor: 'rgba(15, 23, 42, 0.6)',
        border: '1px solid rgba(255, 255, 255, 0.05)', color: 'white',
        transition: 'all 0.2s',
        '& fieldset': { border: 'none' },
        '&:hover': {
            bgcolor: 'rgba(15, 23, 42, 0.8)',
            border: '1px solid rgba(59, 130, 246, 0.5)',
        },
        '&.Mui-focused': {
            bgcolor: 'rgba(15, 23, 42, 0.8)',
            border: '1px solid #3b82f6',
            boxShadow: '0 0 0 4px rgba(59, 130, 246, 0.1)'
        }
    }
};

export default Login;
