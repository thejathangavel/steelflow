import React, { useState, useEffect } from 'react';
import {
    Box, Container, Typography, Stack, Card, CardContent, Button, Chip
} from '@mui/material';
import { useNavigate } from 'react-router-dom';
import FolderIcon from '@mui/icons-material/Folder';
import VisibilityIcon from '@mui/icons-material/Visibility';
import EditIcon from '@mui/icons-material/Edit';
import AdminPanelSettingsIcon from '@mui/icons-material/AdminPanelSettings';
import LogoutIcon from '@mui/icons-material/Logout';
import SecurityIcon from '@mui/icons-material/Security';
import axios from 'axios';

interface UserProject {
    id: string;
    project_name: string;
    description: string;
    role: string;
    status: string;
}

const UserDashboard: React.FC = () => {
    const navigate = useNavigate();
    const userId = localStorage.getItem('user_id') || '';
    const username = localStorage.getItem('username') || '';

    const [projects, setProjects] = useState<UserProject[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchUserProjects();
    }, []);

    const fetchUserProjects = async () => {
        try {
            const response = await axios.get(`http://localhost:8000/api/user/projects/${userId}`);
            setProjects(response.data);
        } catch (error) {
            console.error('Error fetching projects:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleLogout = () => {
        localStorage.clear();
        navigate('/');
    };

    const getRoleIcon = (role: string) => {
        switch (role) {
            case 'viewer':
                return <VisibilityIcon sx={{ fontSize: 20 }} />;
            case 'editor':
                return <EditIcon sx={{ fontSize: 20 }} />;
            case 'admin':
                return <AdminPanelSettingsIcon sx={{ fontSize: 20 }} />;
            default:
                return <VisibilityIcon sx={{ fontSize: 20 }} />;
        }
    };

    const getRoleColor = (role: string) => {
        switch (role) {
            case 'viewer':
                return { bg: 'rgba(59,130,246,0.2)', color: '#3b82f6' };
            case 'editor':
                return { bg: 'rgba(234,179,8,0.2)', color: '#eab308' };
            case 'admin':
                return { bg: 'rgba(239,68,68,0.2)', color: '#ef4444' };
            default:
                return { bg: 'rgba(148,163,184,0.2)', color: '#94a3b8' };
        }
    };

    const getRoleDescription = (role: string) => {
        switch (role) {
            case 'viewer':
                return 'Read Only Access';
            case 'editor':
                return 'Can Upload & Edit';
            case 'admin':
                return 'Full Control';
            default:
                return 'No Access';
        }
    };

    return (
        <Box sx={{
            minHeight: '100vh',
            bgcolor: '#0a0e1a',
            background: 'linear-gradient(135deg, #0a0e1a 0%, #1a1f35 50%, #0f1419 100%)',
            color: 'white',
            py: 4,
            position: 'relative',
            overflow: 'hidden'
        }}>
            {/* Animated Background Pattern */}
            <Box sx={{
                position: 'absolute',
                top: 0,
                left: 0,
                right: 0,
                bottom: 0,
                backgroundImage: `radial-gradient(circle at 25% 25%, rgba(34, 197, 94, 0.05) 0%, transparent 50%),
                                  radial-gradient(circle at 75% 75%, rgba(59, 130, 246, 0.05) 0%, transparent 50%)`,
                pointerEvents: 'none',
                zIndex: 0
            }} />

            <Container maxWidth="xl" sx={{ position: 'relative', zIndex: 1 }}>
                {/* Enhanced Header */}
                <Stack
                    direction="row"
                    justifyContent="space-between"
                    alignItems="center"
                    sx={{
                        mb: 5,
                        p: 3,
                        borderRadius: 4,
                        background: 'linear-gradient(135deg, rgba(34, 197, 94, 0.1) 0%, rgba(59, 130, 246, 0.05) 100%)',
                        backdropFilter: 'blur(10px)',
                        border: '1px solid rgba(255,255,255,0.1)',
                        boxShadow: '0 8px 32px rgba(0,0,0,0.4)'
                    }}
                >
                    <Stack direction="row" alignItems="center" spacing={3}>
                        <Box sx={{
                            width: 60,
                            height: 60,
                            borderRadius: 3,
                            background: 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            boxShadow: '0 4px 20px rgba(34, 197, 94, 0.4)',
                            animation: 'pulse 2s ease-in-out infinite'
                        }}>
                            <SecurityIcon sx={{ fontSize: 36, color: 'white' }} />
                        </Box>
                        <Box>
                            <Typography variant="h4" fontWeight={800} sx={{
                                background: 'linear-gradient(135deg, #ffffff 0%, #22c55e 100%)',
                                backgroundClip: 'text',
                                WebkitBackgroundClip: 'text',
                                WebkitTextFillColor: 'transparent',
                                letterSpacing: '-0.5px'
                            }}>
                                User Dashboard
                            </Typography>
                            <Typography variant="body1" sx={{
                                color: '#94a3b8',
                                fontWeight: 500,
                                display: 'flex',
                                alignItems: 'center',
                                gap: 1,
                                mt: 0.5
                            }}>
                                <span style={{
                                    width: 8,
                                    height: 8,
                                    borderRadius: '50%',
                                    background: '#22c55e',
                                    display: 'inline-block',
                                    boxShadow: '0 0 10px rgba(34, 197, 94, 0.5)'
                                }} />
                                Welcome back, <strong style={{ color: '#fff', marginLeft: 4 }}>{username}</strong>
                            </Typography>
                        </Box>
                    </Stack>
                    <Button
                        variant="outlined"
                        startIcon={<LogoutIcon />}
                        onClick={handleLogout}
                        sx={{
                            borderColor: 'rgba(239, 68, 68, 0.3)',
                            color: '#fca5a5',
                            px: 3,
                            py: 1.5,
                            borderRadius: 2.5,
                            fontWeight: 600,
                            backdropFilter: 'blur(10px)',
                            '&:hover': {
                                borderColor: '#ef4444',
                                bgcolor: 'rgba(239, 68, 68, 0.1)',
                                color: '#ef4444',
                                transform: 'translateY(-2px)',
                                boxShadow: '0 4px 12px rgba(239, 68, 68, 0.3)'
                            },
                            transition: 'all 0.3s ease'
                        }}
                    >
                        Logout
                    </Button>
                </Stack>

                {/* Enhanced Stats Cards */}
                <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', md: 'repeat(3, 1fr)' }, gap: 3, mb: 5 }}>
                    {/* Assigned Projects Card */}
                    <Card sx={{
                        background: 'linear-gradient(135deg, rgba(34,197,94,0.15) 0%, rgba(34,197,94,0.05) 100%)',
                        backdropFilter: 'blur(10px)',
                        border: '1px solid rgba(34,197,94,0.3)',
                        borderRadius: 4,
                        overflow: 'hidden',
                        position: 'relative',
                        transition: 'all 0.3s ease',
                        '&:hover': {
                            transform: 'translateY(-8px)',
                            boxShadow: '0 20px 40px rgba(34,197,94,0.3)',
                            border: '1px solid rgba(34,197,94,0.5)'
                        }
                    }}>
                        <Box sx={{
                            position: 'absolute',
                            top: -20,
                            right: -20,
                            width: 100,
                            height: 100,
                            background: 'radial-gradient(circle, rgba(34,197,94,0.2) 0%, transparent 70%)',
                            borderRadius: '50%'
                        }} />
                        <CardContent sx={{ p: 3, position: 'relative', zIndex: 1 }}>
                            <Stack direction="row" alignItems="center" spacing={2}>
                                <Box sx={{
                                    width: 56,
                                    height: 56,
                                    borderRadius: 3,
                                    background: 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    boxShadow: '0 8px 24px rgba(34,197,94,0.4)'
                                }}>
                                    <FolderIcon sx={{ fontSize: 32, color: 'white' }} />
                                </Box>
                                <Box sx={{ flex: 1 }}>
                                    <Typography variant="h3" fontWeight={800} color="white" sx={{ lineHeight: 1, mb: 0.5 }}>
                                        {projects.length}
                                    </Typography>
                                    <Typography variant="body2" sx={{ color: '#a3e635', fontWeight: 600 }}>
                                        Assigned Projects
                                    </Typography>
                                </Box>
                            </Stack>
                        </CardContent>
                    </Card>

                    {/* Viewer Access Card */}
                    <Card sx={{
                        background: 'linear-gradient(135deg, rgba(59,130,246,0.15) 0%, rgba(59,130,246,0.05) 100%)',
                        backdropFilter: 'blur(10px)',
                        border: '1px solid rgba(59,130,246,0.3)',
                        borderRadius: 4,
                        overflow: 'hidden',
                        position: 'relative',
                        transition: 'all 0.3s ease',
                        '&:hover': {
                            transform: 'translateY(-8px)',
                            boxShadow: '0 20px 40px rgba(59,130,246,0.3)',
                            border: '1px solid rgba(59,130,246,0.5)'
                        }
                    }}>
                        <Box sx={{
                            position: 'absolute',
                            top: -20,
                            right: -20,
                            width: 100,
                            height: 100,
                            background: 'radial-gradient(circle, rgba(59,130,246,0.2) 0%, transparent 70%)',
                            borderRadius: '50%'
                        }} />
                        <CardContent sx={{ p: 3, position: 'relative', zIndex: 1 }}>
                            <Stack direction="row" alignItems="center" spacing={2}>
                                <Box sx={{
                                    width: 56,
                                    height: 56,
                                    borderRadius: 3,
                                    background: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    boxShadow: '0 8px 24px rgba(59,130,246,0.4)'
                                }}>
                                    <VisibilityIcon sx={{ fontSize: 32, color: 'white' }} />
                                </Box>
                                <Box sx={{ flex: 1 }}>
                                    <Typography variant="h3" fontWeight={800} color="white" sx={{ lineHeight: 1, mb: 0.5 }}>
                                        {projects.filter(p => p.role === 'viewer').length}
                                    </Typography>
                                    <Typography variant="body2" sx={{ color: '#93c5fd', fontWeight: 600 }}>
                                        Viewer Access
                                    </Typography>
                                </Box>
                            </Stack>
                        </CardContent>
                    </Card>

                    {/* Edit Access Card */}
                    <Card sx={{
                        background: 'linear-gradient(135deg, rgba(234,179,8,0.15) 0%, rgba(234,179,8,0.05) 100%)',
                        backdropFilter: 'blur(10px)',
                        border: '1px solid rgba(234,179,8,0.3)',
                        borderRadius: 4,
                        overflow: 'hidden',
                        position: 'relative',
                        transition: 'all 0.3s ease',
                        '&:hover': {
                            transform: 'translateY(-8px)',
                            boxShadow: '0 20px 40px rgba(234,179,8,0.3)',
                            border: '1px solid rgba(234,179,8,0.5)'
                        }
                    }}>
                        <Box sx={{
                            position: 'absolute',
                            top: -20,
                            right: -20,
                            width: 100,
                            height: 100,
                            background: 'radial-gradient(circle, rgba(234,179,8,0.2) 0%, transparent 70%)',
                            borderRadius: '50%'
                        }} />
                        <CardContent sx={{ p: 3, position: 'relative', zIndex: 1 }}>
                            <Stack direction="row" alignItems="center" spacing={2}>
                                <Box sx={{
                                    width: 56,
                                    height: 56,
                                    borderRadius: 3,
                                    background: 'linear-gradient(135deg, #eab308 0%, #ca8a04 100%)',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    boxShadow: '0 8px 24px rgba(234,179,8,0.4)'
                                }}>
                                    <EditIcon sx={{ fontSize: 32, color: 'white' }} />
                                </Box>
                                <Box sx={{ flex: 1 }}>
                                    <Typography variant="h3" fontWeight={800} color="white" sx={{ lineHeight: 1, mb: 0.5 }}>
                                        {projects.filter(p => p.role === 'editor' || p.role === 'admin').length}
                                    </Typography>
                                    <Typography variant="body2" sx={{ color: '#fde047', fontWeight: 600 }}>
                                        Edit Access
                                    </Typography>
                                </Box>
                            </Stack>
                        </CardContent>
                    </Card>
                </Box>

                {/* Projects Section */}
                <Typography variant="h4" fontWeight={800} sx={{
                    mb: 4,
                    background: 'linear-gradient(to right, #fff, #94a3b8)',
                    backgroundClip: 'text',
                    textFillColor: 'transparent'
                }}>
                    Your Assigned Projects
                </Typography>

                {loading ? (
                    <Box sx={{ display: 'flex', justifyContent: 'center', p: 8 }}>
                        <Typography sx={{ color: '#94a3b8', fontSize: '1.2rem' }}>Loading projects...</Typography>
                    </Box>
                ) : projects.length === 0 ? (
                    <Card sx={{
                        bgcolor: 'rgba(255,255,255,0.02)',
                        border: '1px dashed rgba(255,255,255,0.1)',
                        borderRadius: 4,
                        p: 8,
                        textAlign: 'center'
                    }}>
                        <FolderIcon sx={{ fontSize: 64, color: 'rgba(255,255,255,0.1)', mb: 2 }} />
                        <Typography variant="h6" color="white" gutterBottom>
                            No projects assigned yet
                        </Typography>
                        <Typography sx={{ color: '#94a3b8' }}>
                            Contact your administrator to get access to projects.
                        </Typography>
                    </Card>
                ) : (
                    <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', md: 'repeat(3, 1fr)' }, gap: 3 }}>
                        {projects.map((project) => {
                            const roleStyle = getRoleColor(project.role);
                            return (
                                <Box key={project.id} sx={{ height: '100%' }}>
                                    <Card sx={{
                                        background: 'rgba(30, 41, 59, 0.4)',
                                        backdropFilter: 'blur(10px)',
                                        border: '1px solid rgba(255,255,255,0.05)',
                                        borderRadius: 4,
                                        transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                                        height: '100%',
                                        display: 'flex',
                                        flexDirection: 'column',
                                        position: 'relative',
                                        overflow: 'hidden',
                                        '&:hover': {
                                            transform: 'translateY(-8px)',
                                            boxShadow: '0 20px 40px rgba(0,0,0,0.4)',
                                            border: '1px solid rgba(34,197,94,0.3)',
                                            '& .project-icon': {
                                                transform: 'scale(1.1) rotate(5deg)'
                                            }
                                        }
                                    }}>
                                        <Box sx={{
                                            position: 'absolute',
                                            top: 0,
                                            left: 0,
                                            right: 0,
                                            height: 4,
                                            background: 'linear-gradient(90deg, #22c55e, #3b82f6)'
                                        }} />

                                        <CardContent sx={{ p: 4, flex: 1, display: 'flex', flexDirection: 'column' }}>
                                            <Stack direction="row" alignItems="flex-start" spacing={2.5} sx={{ mb: 3 }}>
                                                <Box className="project-icon" sx={{
                                                    width: 56,
                                                    height: 56,
                                                    borderRadius: 3,
                                                    background: 'linear-gradient(135deg, rgba(34,197,94,0.2) 0%, rgba(34,197,94,0.1) 100%)',
                                                    display: 'flex',
                                                    alignItems: 'center',
                                                    justifyContent: 'center',
                                                    border: '1px solid rgba(34,197,94,0.2)',
                                                    transition: 'all 0.3s ease'
                                                }}>
                                                    <FolderIcon sx={{ fontSize: 32, color: '#4ade80' }} />
                                                </Box>
                                                <Box sx={{ flex: 1 }}>
                                                    <Typography variant="h5" fontWeight={700} color="white" sx={{ mb: 1, lineHeight: 1.2 }}>
                                                        {project.project_name}
                                                    </Typography>
                                                    <Typography variant="body2" sx={{
                                                        color: '#94a3b8',
                                                        display: '-webkit-box',
                                                        WebkitLineClamp: 2,
                                                        WebkitBoxOrient: 'vertical',
                                                        overflow: 'hidden',
                                                        lineHeight: 1.6
                                                    }}>
                                                        {project.description || 'No description provided'}
                                                    </Typography>
                                                </Box>
                                            </Stack>

                                            <Box sx={{ mt: 'auto' }}>
                                                <Stack direction="row" spacing={1.5} alignItems="center" sx={{ mb: 3 }}>
                                                    <Chip
                                                        icon={getRoleIcon(project.role)}
                                                        label={project.role.toUpperCase()}
                                                        size="small"
                                                        sx={{
                                                            height: 28,
                                                            bgcolor: roleStyle.bg,
                                                            color: roleStyle.color,
                                                            fontWeight: 700,
                                                            border: `1px solid ${roleStyle.color}40`,
                                                            '& .MuiChip-icon': { color: roleStyle.color }
                                                        }}
                                                    />
                                                    <Typography variant="caption" sx={{
                                                        color: '#64748b',
                                                        bgcolor: 'rgba(255,255,255,0.03)',
                                                        px: 1.5,
                                                        py: 0.5,
                                                        borderRadius: 4,
                                                        fontWeight: 500
                                                    }}>
                                                        {getRoleDescription(project.role)}
                                                    </Typography>
                                                </Stack>

                                                <Button
                                                    fullWidth
                                                    onClick={() => {
                                                        localStorage.setItem('current_project_id', project.id);
                                                        localStorage.setItem('current_project_name', project.project_name);
                                                        localStorage.setItem('user_role', project.role);
                                                        navigate('/dashboard');
                                                    }}
                                                    sx={{
                                                        py: 1.5,
                                                        background: 'linear-gradient(to right, rgba(34,197,94,0.1), rgba(34,197,94,0.05))',
                                                        border: '1px solid rgba(34,197,94,0.3)',
                                                        color: '#4ade80',
                                                        fontWeight: 600,
                                                        borderRadius: 2.5,
                                                        textTransform: 'none',
                                                        fontSize: '1rem',
                                                        transition: 'all 0.3s ease',
                                                        '&:hover': {
                                                            background: 'linear-gradient(to right, #22c55e, #16a34a)',
                                                            border: '1px solid #22c55e',
                                                            color: 'white',
                                                            transform: 'translateY(-2px)',
                                                            boxShadow: '0 8px 20px rgba(34,197,94,0.3)'
                                                        }
                                                    }}
                                                >
                                                    Open Project
                                                </Button>
                                            </Box>
                                        </CardContent>
                                    </Card>
                                </Box>
                            );
                        })}
                    </Box>
                )}
            </Container>
        </Box>
    );
};

export default UserDashboard;
