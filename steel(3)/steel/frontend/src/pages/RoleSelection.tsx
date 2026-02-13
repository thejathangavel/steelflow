import React from 'react';
import { Box, Button, Container, Typography, Stack, Card, CardContent } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import AdminPanelSettingsIcon from '@mui/icons-material/AdminPanelSettings';
import PersonIcon from '@mui/icons-material/Person';
import SecurityIcon from '@mui/icons-material/Security';

const RoleSelection: React.FC = () => {
    const navigate = useNavigate();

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

            <Container maxWidth="md" sx={{ position: 'relative', zIndex: 1 }}>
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

                <Typography variant="h4" align="center" fontWeight={700} mb={2}>
                    Select Login Type
                </Typography>
                <Typography variant="body1" align="center" sx={{ color: '#94a3b8', mb: 6 }}>
                    Choose how you want to access the system
                </Typography>

                <Stack direction={{ xs: 'column', md: 'row' }} spacing={4} alignItems="stretch">
                    {/* Admin Login Card */}
                    <Card sx={{
                        flex: 1,
                        bgcolor: 'rgba(255,255,255,0.03)',
                        border: '2px solid rgba(59,130,246,0.3)',
                        borderRadius: 4,
                        transition: 'all 0.3s',
                        cursor: 'pointer',
                        '&:hover': {
                            bgcolor: 'rgba(59,130,246,0.1)',
                            transform: 'translateY(-8px)',
                            borderColor: '#3b82f6',
                            boxShadow: '0 20px 40px rgba(59,130,246,0.3)'
                        }
                    }}
                        onClick={() => navigate('/admin-selection')}
                    >
                        <CardContent sx={{ p: 5, textAlign: 'center' }}>
                            <Box sx={{
                                width: 80,
                                height: 80,
                                borderRadius: '50%',
                                bgcolor: 'rgba(59,130,246,0.2)',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                mx: 'auto',
                                mb: 3
                            }}>
                                <AdminPanelSettingsIcon sx={{ fontSize: 48, color: '#3b82f6' }} />
                            </Box>
                            <Typography variant="h5" fontWeight={700} mb={2} color="white">
                                Admin Login
                            </Typography>
                            <Typography variant="body2" sx={{ color: '#94a3b8', mb: 3 }}>
                                Manage users, projects, and permissions
                            </Typography>
                            <Button
                                variant="contained"
                                fullWidth
                                sx={{
                                    py: 1.5,
                                    bgcolor: '#2563eb',
                                    '&:hover': { bgcolor: '#1d4ed8' },
                                    borderRadius: 2,
                                    fontWeight: 600
                                }}
                            >
                                Continue as Admin
                            </Button>
                        </CardContent>
                    </Card>

                    {/* User Login Card */}
                    <Card sx={{
                        flex: 1,
                        bgcolor: 'rgba(255,255,255,0.03)',
                        border: '2px solid rgba(34,197,94,0.3)',
                        borderRadius: 4,
                        transition: 'all 0.3s',
                        cursor: 'pointer',
                        '&:hover': {
                            bgcolor: 'rgba(34,197,94,0.1)',
                            transform: 'translateY(-8px)',
                            borderColor: '#22c55e',
                            boxShadow: '0 20px 40px rgba(34,197,94,0.3)'
                        }
                    }}
                        onClick={() => navigate('/user-login')}
                    >
                        <CardContent sx={{ p: 5, textAlign: 'center' }}>
                            <Box sx={{
                                width: 80,
                                height: 80,
                                borderRadius: '50%',
                                bgcolor: 'rgba(34,197,94,0.2)',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                mx: 'auto',
                                mb: 3
                            }}>
                                <PersonIcon sx={{ fontSize: 48, color: '#22c55e' }} />
                            </Box>
                            <Typography variant="h5" fontWeight={700} mb={2} color="white">
                                User Login
                            </Typography>
                            <Typography variant="body2" sx={{ color: '#94a3b8', mb: 3 }}>
                                Access your assigned projects
                            </Typography>
                            <Button
                                variant="contained"
                                fullWidth
                                sx={{
                                    py: 1.5,
                                    bgcolor: '#16a34a',
                                    '&:hover': { bgcolor: '#15803d' },
                                    borderRadius: 2,
                                    fontWeight: 600
                                }}
                            >
                                Continue as User
                            </Button>
                        </CardContent>
                    </Card>
                </Stack>

                <Box sx={{ textAlign: 'center', mt: 4 }}>
                    <Button
                        variant="text"
                        onClick={() => navigate('/')}
                        sx={{
                            color: '#94a3b8',
                            '&:hover': { color: 'white' }
                        }}
                    >
                        ← Back to Home
                    </Button>
                </Box>
            </Container>
        </Box>
    );
};

export default RoleSelection;
