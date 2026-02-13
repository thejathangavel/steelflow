import React, { useState, useEffect } from 'react';
import { Box, Button, Container, Typography, Stack, Card, CardContent, Avatar, CircularProgress } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import SecurityIcon from '@mui/icons-material/Security';
import axios from 'axios';

interface Admin {
    id: string;
    username: string;
    email: string;
}

const AdminSelection: React.FC = () => {
    const navigate = useNavigate();
    const [admins, setAdmins] = useState<Admin[]>([]);
    const [loading, setLoading] = useState(true);

    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        fetchAdmins();
    }, []);

    const fetchAdmins = async () => {
        try {
            setError(null);
            const response = await axios.get('http://localhost:8000/api/admin/list');
            console.log("Admins fetched:", response.data);
            if (Array.isArray(response.data) && response.data.length > 0) {
                setAdmins(response.data);
            } else {
                setAdmins([]);
            }
        } catch (err: any) {
            console.error('Error fetching admins:', err);
            setError('Failed to load admin list. Please check if backend is running.');
            // Fallback for development if API fails - purely optional but helpful
            // setAdmins([{id: '1', username: 'admin (fallback)', email: 'admin@local'}]); 
        } finally {
            setLoading(false);
        }
    };

    const handleAdminSelect = (adminUsername: string) => {
        navigate('/admin-login', { state: { selectedAdmin: adminUsername } });
    };

    const getAvatarColor = (index: number) => {
        const colors = ['#3b82f6', '#ef4444', '#22c55e', '#eab308', '#a855f7'];
        return colors[index % colors.length];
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
                    Select Admin Account
                </Typography>
                <Typography variant="body1" align="center" sx={{ color: '#94a3b8', mb: 6 }}>
                    Choose your admin profile to continue
                </Typography>

                {loading ? (
                    <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
                        <CircularProgress sx={{ color: '#3b82f6' }} />
                    </Box>
                ) : error ? (
                    <Box sx={{ textAlign: 'center', py: 4 }}>
                        <Typography color="error" mb={2}>{error}</Typography>
                        <Button variant="outlined" color="primary" onClick={fetchAdmins}>Retry</Button>
                    </Box>
                ) : admins.length === 0 ? (
                    <Box sx={{ textAlign: 'center', py: 4 }}>
                        <Typography sx={{ color: '#94a3b8' }}>No registered admin accounts found.</Typography>
                    </Box>
                ) : (
                    <Stack spacing={3}>
                        {admins.map((admin, index) => (
                            <Card
                                key={admin.id || index}
                                sx={{
                                    bgcolor: 'rgba(255,255,255,0.03)',
                                    border: '1px solid rgba(255,255,255,0.1)',
                                    borderRadius: 3,
                                    transition: 'all 0.3s',
                                    cursor: 'pointer',
                                    '&:hover': {
                                        bgcolor: 'rgba(255,255,255,0.08)',
                                        transform: 'translateX(8px)',
                                        borderColor: '#3b82f6',
                                        boxShadow: '0 8px 24px rgba(59,130,246,0.3)'
                                    }
                                }}
                                onClick={() => handleAdminSelect(admin.username)}
                            >
                                <CardContent sx={{ p: 3 }}>
                                    <Stack direction="row" alignItems="center" spacing={3}>
                                        <Avatar
                                            sx={{
                                                width: 60,
                                                height: 60,
                                                bgcolor: getAvatarColor(index),
                                                fontSize: '1.5rem',
                                                fontWeight: 700
                                            }}
                                        >
                                            {admin.username ? admin.username.charAt(0).toUpperCase() : '?'}
                                        </Avatar>
                                        <Box sx={{ flex: 1 }}>
                                            <Typography variant="h6" fontWeight={700} color="white">
                                                {admin.username ? (admin.username.charAt(0).toUpperCase() + admin.username.slice(1)) : 'Unknown'}
                                            </Typography>
                                            <Typography variant="body2" sx={{ color: '#94a3b8' }}>
                                                {admin.email}
                                            </Typography>
                                        </Box>
                                        <Button
                                            variant="contained"
                                            sx={{
                                                bgcolor: '#2563eb',
                                                '&:hover': { bgcolor: '#1d4ed8' },
                                                borderRadius: 2,
                                                px: 4
                                            }}
                                        >
                                            Select
                                        </Button>
                                    </Stack>
                                </CardContent>
                            </Card>
                        ))}
                    </Stack>
                )}

                <Box sx={{ textAlign: 'center', mt: 4 }}>
                    <Button
                        variant="text"
                        onClick={() => navigate('/role-selection')}
                        sx={{
                            color: '#94a3b8',
                            '&:hover': { color: 'white' }
                        }}
                    >
                        ← Back to Role Selection
                    </Button>
                </Box>
            </Container>
        </Box>
    );
};

export default AdminSelection;
