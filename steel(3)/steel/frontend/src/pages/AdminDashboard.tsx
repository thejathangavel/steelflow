import React, { useState, useEffect } from 'react';
import {
    Box, Container, Typography, Stack, Card, CardContent, Button,
    Dialog, DialogTitle, DialogContent, DialogActions, TextField,
    Table, TableBody, TableCell, TableContainer, TableHead, TableRow,
    Chip, Select, MenuItem, FormControl, InputLabel,
    Alert, Snackbar, Avatar, Fade, Zoom, Grow
} from '@mui/material';
import { useNavigate } from 'react-router-dom';
import PeopleIcon from '@mui/icons-material/People';
import FolderIcon from '@mui/icons-material/Folder';
import AdminPanelSettingsIcon from '@mui/icons-material/AdminPanelSettings';
import AddIcon from '@mui/icons-material/Add';
import LogoutIcon from '@mui/icons-material/Logout';
import SecurityIcon from '@mui/icons-material/Security';
import EmailIcon from '@mui/icons-material/Email';
import RocketLaunchIcon from '@mui/icons-material/RocketLaunch';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import VerifiedUserIcon from '@mui/icons-material/VerifiedUser';
import axios from 'axios';

interface User {
    id: string;
    username: string;
    email: string;
    status: string;
}

interface Project {
    id: string;
    project_name: string;
    description: string;
    status: string;
}

const AdminDashboard: React.FC = () => {
    const navigate = useNavigate();
    const adminId = localStorage.getItem('admin_id') || '';
    const username = localStorage.getItem('username') || '';

    const [users, setUsers] = useState<User[]>([]);
    const [projects, setProjects] = useState<Project[]>([]);

    // Dialog states
    const [openUserDialog, setOpenUserDialog] = useState(false);
    const [openProjectDialog, setOpenProjectDialog] = useState(false);
    const [openPermissionDialog, setOpenPermissionDialog] = useState(false);
    const [openAdminDialog, setOpenAdminDialog] = useState(false);

    // Form states
    const [newUser, setNewUser] = useState({ username: '', email: '', password: '' });
    const [newProject, setNewProject] = useState({ project_name: '', description: '' });
    const [newPermission, setNewPermission] = useState({ user_id: '', project_id: '', role: 'viewer' });
    const [newAdmin, setNewAdmin] = useState({ username: '', email: '', password: '' });

    // Notification
    const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' as 'success' | 'error' });

    useEffect(() => {
        fetchUsers();
        fetchProjects();
    }, []);

    const fetchUsers = async () => {
        try {
            const response = await axios.get('http://localhost:8000/api/admin/users/list');
            setUsers(response.data);
        } catch (error) {
            console.error('Error fetching users:', error);
        }
    };

    const fetchProjects = async () => {
        try {
            const response = await axios.get('http://localhost:8000/api/admin/projects/list');
            setProjects(response.data);
        } catch (error) {
            console.error('Error fetching projects:', error);
        }
    };

    const handleCreateUser = async () => {
        try {
            await axios.post('http://localhost:8000/api/admin/users/create', newUser);
            setSnackbar({ open: true, message: 'User created successfully!', severity: 'success' });
            setOpenUserDialog(false);
            setNewUser({ username: '', email: '', password: '' });
            fetchUsers();
        } catch (error: any) {
            setSnackbar({ open: true, message: error.response?.data?.detail || 'Error creating user', severity: 'error' });
        }
    };

    const handleCreateProject = async () => {
        try {
            await axios.post(`http://localhost:8000/api/admin/projects/create?admin_id=${adminId}`, newProject);
            setSnackbar({ open: true, message: 'Project created successfully!', severity: 'success' });
            setOpenProjectDialog(false);
            setNewProject({ project_name: '', description: '' });
            fetchProjects();
        } catch (error: any) {
            setSnackbar({ open: true, message: error.response?.data?.detail || 'Error creating project', severity: 'error' });
        }
    };

    const handleAssignPermission = async () => {
        try {
            await axios.post(`http://localhost:8000/api/admin/permissions/assign?admin_id=${adminId}`, newPermission);
            setSnackbar({ open: true, message: 'Permission assigned successfully!', severity: 'success' });
            setOpenPermissionDialog(false);
            setNewPermission({ user_id: '', project_id: '', role: 'viewer' });
        } catch (error: any) {
            setSnackbar({ open: true, message: error.response?.data?.detail || 'Error assigning permission', severity: 'error' });
        }
    };

    const handleCreateAdmin = async () => {
        try {
            await axios.post(`http://localhost:8000/api/admin/create?created_by_admin_id=${adminId}`, newAdmin);
            setSnackbar({ open: true, message: 'Admin created successfully!', severity: 'success' });
            setOpenAdminDialog(false);
            setNewAdmin({ username: '', email: '', password: '' });
        } catch (error: any) {
            setSnackbar({ open: true, message: error.response?.data?.detail || 'Error creating admin', severity: 'error' });
        }
    };

    const handleSendProjectsEmail = async (userId: string, userName: string) => {
        try {
            const response = await axios.post(`http://localhost:8000/api/admin/users/${userId}/send-projects-email?admin_id=${adminId}`);
            if (response.data.success) {
                setSnackbar({
                    open: true,
                    message: `Projects email sent to ${userName}! (${response.data.projects_count} projects)`,
                    severity: 'success'
                });
            } else {
                setSnackbar({
                    open: true,
                    message: response.data.message || 'No projects to send',
                    severity: 'error'
                });
            }
        } catch (error: any) {
            setSnackbar({ open: true, message: error.response?.data?.detail || 'Error sending email', severity: 'error' });
        }
    };

    const handleLogout = () => {
        localStorage.clear();
        navigate('/');
    };

    return (
        <Box sx={{
            minHeight: '100vh',
            background: 'linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%)',
            position: 'relative',
            overflow: 'hidden',
            '&::before': {
                content: '""',
                position: 'absolute',
                top: 0,
                left: 0,
                right: 0,
                bottom: 0,
                background: 'radial-gradient(circle at 20% 50%, rgba(59, 130, 246, 0.1) 0%, transparent 50%), radial-gradient(circle at 80% 80%, rgba(168, 85, 247, 0.1) 0%, transparent 50%)',
                pointerEvents: 'none'
            }
        }}>
            <Container maxWidth="xl" sx={{ position: 'relative', zIndex: 1, py: 4 }}>
                {/* Header */}
                <Fade in timeout={800}>
                    <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 5 }}>
                        <Stack direction="row" alignItems="center" spacing={3}>
                            <Box sx={{
                                width: 70,
                                height: 70,
                                borderRadius: '20px',
                                background: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                boxShadow: '0 8px 32px rgba(59, 130, 246, 0.4)',
                                animation: 'pulse 2s ease-in-out infinite',
                                '@keyframes pulse': {
                                    '0%, 100%': { transform: 'scale(1)' },
                                    '50%': { transform: 'scale(1.05)' }
                                }
                            }}>
                                <SecurityIcon sx={{ fontSize: 40, color: 'white' }} />
                            </Box>
                            <Box>
                                <Typography variant="h3" fontWeight={900} sx={{
                                    background: 'linear-gradient(135deg, #ffffff 0%, #94a3b8 100%)',
                                    backgroundClip: 'text',
                                    WebkitBackgroundClip: 'text',
                                    WebkitTextFillColor: 'transparent',
                                    mb: 0.5
                                }}>
                                    Admin Dashboard
                                </Typography>
                                <Stack direction="row" alignItems="center" spacing={1}>
                                    <VerifiedUserIcon sx={{ fontSize: 18, color: '#22c55e' }} />
                                    <Typography variant="body1" sx={{ color: '#94a3b8', fontWeight: 500 }}>
                                        Welcome back, <span style={{ color: '#3b82f6', fontWeight: 700 }}>{username}</span>
                                    </Typography>
                                </Stack>
                            </Box>
                        </Stack>
                        <Button
                            variant="outlined"
                            startIcon={<LogoutIcon />}
                            onClick={handleLogout}
                            sx={{
                                borderColor: 'rgba(239, 68, 68, 0.3)',
                                color: '#ef4444',
                                px: 3,
                                py: 1.5,
                                borderRadius: '12px',
                                fontWeight: 600,
                                transition: 'all 0.3s ease',
                                '&:hover': {
                                    borderColor: '#ef4444',
                                    bgcolor: 'rgba(239, 68, 68, 0.1)',
                                    transform: 'translateY(-2px)',
                                    boxShadow: '0 8px 24px rgba(239, 68, 68, 0.3)'
                                }
                            }}
                        >
                            Logout
                        </Button>
                    </Stack>
                </Fade>

                {/* Stats Cards */}
                <Box sx={{ display: 'flex', gap: 3, mb: 5, flexWrap: 'wrap' }}>
                    {[
                        {
                            icon: PeopleIcon,
                            value: users.length,
                            label: 'Total Users',
                            color: '#3b82f6',
                            gradient: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
                            delay: 200
                        },
                        {
                            icon: FolderIcon,
                            value: projects.length,
                            label: 'Active Projects',
                            color: '#22c55e',
                            gradient: 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)',
                            delay: 400
                        },
                        {
                            icon: AdminPanelSettingsIcon,
                            value: 'RBAC',
                            label: 'Role-Based Access',
                            color: '#a855f7',
                            gradient: 'linear-gradient(135deg, #a855f7 0%, #9333ea 100%)',
                            delay: 600
                        }
                    ].map((stat, index) => (
                        <Zoom in timeout={stat.delay} key={index}>
                            <Box sx={{ flex: '1 1 300px' }}>
                                <Card sx={{
                                    background: `linear-gradient(135deg, ${stat.color}15 0%, ${stat.color}05 100%)`,
                                    border: `1px solid ${stat.color}30`,
                                    borderRadius: '20px',
                                    overflow: 'hidden',
                                    position: 'relative',
                                    transition: 'all 0.4s cubic-bezier(0.4, 0, 0.2, 1)',
                                    '&:hover': {
                                        transform: 'translateY(-8px)',
                                        boxShadow: `0 20px 40px ${stat.color}40`,
                                        border: `1px solid ${stat.color}60`
                                    },
                                    '&::before': {
                                        content: '""',
                                        position: 'absolute',
                                        top: 0,
                                        right: 0,
                                        width: '150px',
                                        height: '150px',
                                        background: stat.gradient,
                                        opacity: 0.1,
                                        borderRadius: '50%',
                                        transform: 'translate(50%, -50%)'
                                    }
                                }}>
                                    <CardContent sx={{ p: 3 }}>
                                        <Stack direction="row" alignItems="center" spacing={3}>
                                            <Box sx={{
                                                width: 70,
                                                height: 70,
                                                borderRadius: '16px',
                                                background: stat.gradient,
                                                display: 'flex',
                                                alignItems: 'center',
                                                justifyContent: 'center',
                                                boxShadow: `0 8px 24px ${stat.color}40`
                                            }}>
                                                <stat.icon sx={{ fontSize: 36, color: 'white' }} />
                                            </Box>
                                            <Box sx={{ flex: 1 }}>
                                                <Typography variant="h3" fontWeight={800} color="white" sx={{ mb: 0.5 }}>
                                                    {stat.value}
                                                </Typography>
                                                <Typography variant="body2" sx={{ color: '#94a3b8', fontWeight: 500 }}>
                                                    {stat.label}
                                                </Typography>
                                            </Box>
                                            <TrendingUpIcon sx={{ fontSize: 28, color: stat.color, opacity: 0.5 }} />
                                        </Stack>
                                    </CardContent>
                                </Card>
                            </Box>
                        </Zoom>
                    ))}
                </Box>

                {/* Action Buttons */}
                <Grow in timeout={800}>
                    <Box sx={{ display: 'flex', gap: 2, mb: 5, flexWrap: 'wrap' }}>
                        {[
                            { label: 'Create User', icon: AddIcon, color: '#2563eb', onClick: () => setOpenUserDialog(true) },
                            { label: 'Create Project', icon: RocketLaunchIcon, color: '#16a34a', onClick: () => setOpenProjectDialog(true) },
                            { label: 'Assign Permission', icon: VerifiedUserIcon, color: '#a855f7', onClick: () => setOpenPermissionDialog(true) },
                            { label: 'Add Admin', icon: AdminPanelSettingsIcon, color: '#eab308', onClick: () => setOpenAdminDialog(true) }
                        ].map((action, index) => (
                            <Box key={index} sx={{ flex: '1 1 calc(25% - 12px)', minWidth: '200px' }}>
                                <Button
                                    fullWidth
                                    variant="contained"
                                    startIcon={<action.icon />}
                                    onClick={action.onClick}
                                    sx={{
                                        py: 2,
                                        borderRadius: '14px',
                                        background: `linear-gradient(135deg, ${action.color} 0%, ${action.color}dd 100%)`,
                                        fontWeight: 700,
                                        fontSize: '0.95rem',
                                        textTransform: 'none',
                                        boxShadow: `0 8px 24px ${action.color}40`,
                                        transition: 'all 0.3s ease',
                                        '&:hover': {
                                            transform: 'translateY(-4px)',
                                            boxShadow: `0 12px 32px ${action.color}60`,
                                            background: `linear-gradient(135deg, ${action.color}ee 0%, ${action.color} 100%)`
                                        }
                                    }}
                                >
                                    {action.label}
                                </Button>
                            </Box>
                        ))}
                    </Box>
                </Grow>

                {/* Users Table */}
                <Fade in timeout={1000}>
                    <Card sx={{
                        mb: 4,
                        background: 'rgba(255, 255, 255, 0.02)',
                        backdropFilter: 'blur(20px)',
                        border: '1px solid rgba(255, 255, 255, 0.08)',
                        borderRadius: '24px',
                        overflow: 'hidden',
                        boxShadow: '0 20px 60px rgba(0, 0, 0, 0.3)'
                    }}>
                        <CardContent sx={{ p: 4 }}>
                            <Stack direction="row" alignItems="center" spacing={2} sx={{ mb: 3 }}>
                                <Box sx={{
                                    width: 48,
                                    height: 48,
                                    borderRadius: '12px',
                                    background: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center'
                                }}>
                                    <PeopleIcon sx={{ color: 'white', fontSize: 24 }} />
                                </Box>
                                <Typography variant="h5" fontWeight={800} color="white">
                                    Manage Users
                                </Typography>
                            </Stack>
                            <TableContainer sx={{
                                borderRadius: '16px',
                                background: 'rgba(0, 0, 0, 0.2)'
                            }}>
                                <Table>
                                    <TableHead>
                                        <TableRow sx={{
                                            background: 'linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(37, 99, 235, 0.1) 100%)'
                                        }}>
                                            <TableCell sx={{ color: '#94a3b8', fontWeight: 700, fontSize: '0.9rem', py: 2 }}>Username</TableCell>
                                            <TableCell sx={{ color: '#94a3b8', fontWeight: 700, fontSize: '0.9rem' }}>Email</TableCell>
                                            <TableCell sx={{ color: '#94a3b8', fontWeight: 700, fontSize: '0.9rem' }}>Status</TableCell>
                                            <TableCell sx={{ color: '#94a3b8', fontWeight: 700, fontSize: '0.9rem' }}>Actions</TableCell>
                                        </TableRow>
                                    </TableHead>
                                    <TableBody>
                                        {users.map((user) => (
                                            <TableRow
                                                key={user.id}
                                                sx={{
                                                    transition: 'all 0.2s ease',
                                                    '&:hover': {
                                                        background: 'rgba(59, 130, 246, 0.05)',
                                                        transform: 'scale(1.01)'
                                                    }
                                                }}
                                            >
                                                <TableCell sx={{ color: 'white', fontWeight: 600, py: 2.5 }}>
                                                    <Stack direction="row" alignItems="center" spacing={2.5}>
                                                        <Avatar sx={{
                                                            width: 36,
                                                            height: 36,
                                                            background: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
                                                            fontSize: '0.9rem',
                                                            fontWeight: 700
                                                        }}>
                                                            {user.username.charAt(0).toUpperCase()}
                                                        </Avatar>
                                                        <Typography sx={{ color: 'white', fontWeight: 600 }}>
                                                            {user.username}
                                                        </Typography>
                                                    </Stack>
                                                </TableCell>
                                                <TableCell sx={{ color: '#94a3b8' }}>{user.email}</TableCell>
                                                <TableCell>
                                                    <Chip
                                                        label={user.status}
                                                        size="small"
                                                        sx={{
                                                            bgcolor: user.status === 'active' ? 'rgba(34, 197, 94, 0.15)' : 'rgba(239, 68, 68, 0.15)',
                                                            color: user.status === 'active' ? '#22c55e' : '#ef4444',
                                                            fontWeight: 700,
                                                            borderRadius: '8px',
                                                            border: `1px solid ${user.status === 'active' ? '#22c55e40' : '#ef444440'}`
                                                        }}
                                                    />
                                                </TableCell>
                                                <TableCell>
                                                    <Button
                                                        size="small"
                                                        variant="contained"
                                                        startIcon={<EmailIcon />}
                                                        onClick={() => handleSendProjectsEmail(user.id, user.username)}
                                                        sx={{
                                                            background: 'linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%)',
                                                            color: 'white',
                                                            fontWeight: 700,
                                                            borderRadius: '10px',
                                                            px: 2,
                                                            textTransform: 'none',
                                                            fontSize: '0.75rem',
                                                            boxShadow: '0 4px 12px rgba(139, 92, 246, 0.3)',
                                                            transition: 'all 0.3s ease',
                                                            '&:hover': {
                                                                transform: 'translateY(-2px)',
                                                                boxShadow: '0 8px 20px rgba(139, 92, 246, 0.4)'
                                                            }
                                                        }}
                                                    >
                                                        Send Email
                                                    </Button>
                                                </TableCell>
                                            </TableRow>
                                        ))}
                                    </TableBody>
                                </Table>
                            </TableContainer>
                        </CardContent>
                    </Card>
                </Fade>

                {/* Projects Table */}
                <Fade in timeout={1200}>
                    <Card sx={{
                        background: 'rgba(255, 255, 255, 0.02)',
                        backdropFilter: 'blur(20px)',
                        border: '1px solid rgba(255, 255, 255, 0.08)',
                        borderRadius: '24px',
                        overflow: 'hidden',
                        boxShadow: '0 20px 60px rgba(0, 0, 0, 0.3)'
                    }}>
                        <CardContent sx={{ p: 4 }}>
                            <Stack direction="row" alignItems="center" spacing={2} sx={{ mb: 3 }}>
                                <Box sx={{
                                    width: 48,
                                    height: 48,
                                    borderRadius: '12px',
                                    background: 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center'
                                }}>
                                    <FolderIcon sx={{ color: 'white', fontSize: 24 }} />
                                </Box>
                                <Typography variant="h5" fontWeight={800} color="white">
                                    View All Projects
                                </Typography>
                            </Stack>
                            <TableContainer sx={{
                                borderRadius: '16px',
                                background: 'rgba(0, 0, 0, 0.2)'
                            }}>
                                <Table>
                                    <TableHead>
                                        <TableRow sx={{
                                            background: 'linear-gradient(135deg, rgba(34, 197, 94, 0.1) 0%, rgba(22, 163, 74, 0.1) 100%)'
                                        }}>
                                            <TableCell sx={{ color: '#94a3b8', fontWeight: 700, fontSize: '0.9rem', py: 2 }}>Project Name</TableCell>
                                            <TableCell sx={{ color: '#94a3b8', fontWeight: 700, fontSize: '0.9rem' }}>Description</TableCell>
                                            <TableCell sx={{ color: '#94a3b8', fontWeight: 700, fontSize: '0.9rem' }}>Status</TableCell>
                                            <TableCell sx={{ color: '#94a3b8', fontWeight: 700, fontSize: '0.9rem' }}>Actions</TableCell>
                                        </TableRow>
                                    </TableHead>
                                    <TableBody>
                                        {projects.map((project) => (
                                            <TableRow
                                                key={project.id}
                                                sx={{
                                                    transition: 'all 0.2s ease',
                                                    '&:hover': {
                                                        background: 'rgba(34, 197, 94, 0.05)',
                                                        transform: 'scale(1.01)'
                                                    }
                                                }}
                                            >
                                                <TableCell sx={{ color: 'white', fontWeight: 600, py: 2.5 }}>
                                                    <Stack direction="row" alignItems="center" spacing={2.5}>
                                                        <Box sx={{
                                                            width: 36,
                                                            height: 36,
                                                            borderRadius: '10px',
                                                            background: 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)',
                                                            display: 'flex',
                                                            alignItems: 'center',
                                                            justifyContent: 'center'
                                                        }}>
                                                            <FolderIcon sx={{ fontSize: 20, color: 'white' }} />
                                                        </Box>
                                                        <Typography sx={{ color: 'white', fontWeight: 600 }}>
                                                            {project.project_name}
                                                        </Typography>
                                                    </Stack>
                                                </TableCell>
                                                <TableCell sx={{ color: '#94a3b8' }}>{project.description || 'No description'}</TableCell>
                                                <TableCell>
                                                    <Chip
                                                        label={project.status}
                                                        size="small"
                                                        sx={{
                                                            bgcolor: 'rgba(34, 197, 94, 0.15)',
                                                            color: '#22c55e',
                                                            fontWeight: 700,
                                                            borderRadius: '8px',
                                                            border: '1px solid #22c55e40'
                                                        }}
                                                    />
                                                </TableCell>
                                                <TableCell>
                                                    <Button
                                                        size="small"
                                                        variant="contained"
                                                        onClick={() => {
                                                            localStorage.setItem('current_project_id', project.id);
                                                            localStorage.setItem('current_project_name', project.project_name);
                                                            localStorage.setItem('user_role', 'admin');
                                                            navigate('/dashboard');
                                                        }}
                                                        sx={{
                                                            background: 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)',
                                                            color: 'white',
                                                            fontWeight: 700,
                                                            borderRadius: '10px',
                                                            px: 3,
                                                            textTransform: 'none',
                                                            boxShadow: '0 4px 12px rgba(34, 197, 94, 0.3)',
                                                            transition: 'all 0.3s ease',
                                                            '&:hover': {
                                                                transform: 'translateY(-2px)',
                                                                boxShadow: '0 8px 20px rgba(34, 197, 94, 0.4)'
                                                            }
                                                        }}
                                                    >
                                                        Open Project
                                                    </Button>
                                                </TableCell>
                                            </TableRow>
                                        ))}
                                    </TableBody>
                                </Table>
                            </TableContainer>
                        </CardContent>
                    </Card>
                </Fade>
            </Container>

            {/* Create User Dialog */}
            <Dialog
                open={openUserDialog}
                onClose={() => setOpenUserDialog(false)}
                maxWidth="sm"
                fullWidth
                PaperProps={{
                    sx: {
                        borderRadius: '24px',
                        background: 'linear-gradient(135deg, #1e293b 0%, #0f172a 100%)',
                        border: '1px solid rgba(59, 130, 246, 0.2)',
                        boxShadow: '0 24px 48px rgba(0, 0, 0, 0.5)'
                    }
                }}
            >
                <DialogTitle sx={{
                    background: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
                    color: 'white',
                    fontWeight: 800,
                    fontSize: '1.5rem',
                    py: 3
                }}>
                    Create New User
                </DialogTitle>
                <DialogContent sx={{ pt: 4, pb: 2 }}>
                    <Stack spacing={3}>
                        <TextField
                            label="Username"
                            fullWidth
                            value={newUser.username}
                            onChange={(e) => setNewUser({ ...newUser, username: e.target.value })}
                            sx={{
                                '& .MuiInputLabel-root': { color: '#94a3b8', fontWeight: 600 },
                                '& .MuiOutlinedInput-root': {
                                    color: 'white',
                                    borderRadius: '12px',
                                    '& fieldset': { borderColor: 'rgba(148, 163, 184, 0.2)' },
                                    '&:hover fieldset': { borderColor: '#3b82f6' },
                                    '&.Mui-focused fieldset': { borderColor: '#3b82f6', borderWidth: 2 }
                                }
                            }}
                        />
                        <TextField
                            label="Email"
                            type="email"
                            fullWidth
                            value={newUser.email}
                            onChange={(e) => setNewUser({ ...newUser, email: e.target.value })}
                            sx={{
                                '& .MuiInputLabel-root': { color: '#94a3b8', fontWeight: 600 },
                                '& .MuiOutlinedInput-root': {
                                    color: 'white',
                                    borderRadius: '12px',
                                    '& fieldset': { borderColor: 'rgba(148, 163, 184, 0.2)' },
                                    '&:hover fieldset': { borderColor: '#3b82f6' },
                                    '&.Mui-focused fieldset': { borderColor: '#3b82f6', borderWidth: 2 }
                                }
                            }}
                        />
                        <TextField
                            label="Password"
                            type="password"
                            fullWidth
                            value={newUser.password}
                            onChange={(e) => setNewUser({ ...newUser, password: e.target.value })}
                            sx={{
                                '& .MuiInputLabel-root': { color: '#94a3b8', fontWeight: 600 },
                                '& .MuiOutlinedInput-root': {
                                    color: 'white',
                                    borderRadius: '12px',
                                    '& fieldset': { borderColor: 'rgba(148, 163, 184, 0.2)' },
                                    '&:hover fieldset': { borderColor: '#3b82f6' },
                                    '&.Mui-focused fieldset': { borderColor: '#3b82f6', borderWidth: 2 }
                                }
                            }}
                        />
                    </Stack>
                </DialogContent>
                <DialogActions sx={{ p: 3, gap: 2 }}>
                    <Button
                        onClick={() => setOpenUserDialog(false)}
                        sx={{
                            color: '#94a3b8',
                            fontWeight: 600,
                            px: 3,
                            borderRadius: '10px',
                            '&:hover': { bgcolor: 'rgba(148, 163, 184, 0.1)' }
                        }}
                    >
                        Cancel
                    </Button>
                    <Button
                        onClick={handleCreateUser}
                        variant="contained"
                        sx={{
                            background: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
                            fontWeight: 700,
                            px: 4,
                            borderRadius: '10px',
                            boxShadow: '0 4px 12px rgba(59, 130, 246, 0.4)',
                            '&:hover': {
                                boxShadow: '0 6px 16px rgba(59, 130, 246, 0.5)'
                            }
                        }}
                    >
                        Create User
                    </Button>
                </DialogActions>
            </Dialog>

            {/* Create Project Dialog */}
            <Dialog
                open={openProjectDialog}
                onClose={() => setOpenProjectDialog(false)}
                maxWidth="sm"
                fullWidth
                PaperProps={{
                    sx: {
                        borderRadius: '24px',
                        background: 'linear-gradient(135deg, #1e293b 0%, #0f172a 100%)',
                        border: '1px solid rgba(34, 197, 94, 0.2)',
                        boxShadow: '0 24px 48px rgba(0, 0, 0, 0.5)'
                    }
                }}
            >
                <DialogTitle sx={{
                    background: 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)',
                    color: 'white',
                    fontWeight: 800,
                    fontSize: '1.5rem',
                    py: 3
                }}>
                    Create New Project
                </DialogTitle>
                <DialogContent sx={{ pt: 4, pb: 2 }}>
                    <Stack spacing={3}>
                        <TextField
                            label="Project Name"
                            fullWidth
                            value={newProject.project_name}
                            onChange={(e) => setNewProject({ ...newProject, project_name: e.target.value })}
                            sx={{
                                '& .MuiInputLabel-root': { color: '#94a3b8', fontWeight: 600 },
                                '& .MuiOutlinedInput-root': {
                                    color: 'white',
                                    borderRadius: '12px',
                                    '& fieldset': { borderColor: 'rgba(148, 163, 184, 0.2)' },
                                    '&:hover fieldset': { borderColor: '#22c55e' },
                                    '&.Mui-focused fieldset': { borderColor: '#22c55e', borderWidth: 2 }
                                }
                            }}
                        />
                        <TextField
                            label="Description"
                            fullWidth
                            multiline
                            rows={4}
                            value={newProject.description}
                            onChange={(e) => setNewProject({ ...newProject, description: e.target.value })}
                            sx={{
                                '& .MuiInputLabel-root': { color: '#94a3b8', fontWeight: 600 },
                                '& .MuiOutlinedInput-root': {
                                    color: 'white',
                                    borderRadius: '12px',
                                    '& fieldset': { borderColor: 'rgba(148, 163, 184, 0.2)' },
                                    '&:hover fieldset': { borderColor: '#22c55e' },
                                    '&.Mui-focused fieldset': { borderColor: '#22c55e', borderWidth: 2 }
                                }
                            }}
                        />
                    </Stack>
                </DialogContent>
                <DialogActions sx={{ p: 3, gap: 2 }}>
                    <Button
                        onClick={() => setOpenProjectDialog(false)}
                        sx={{
                            color: '#94a3b8',
                            fontWeight: 600,
                            px: 3,
                            borderRadius: '10px',
                            '&:hover': { bgcolor: 'rgba(148, 163, 184, 0.1)' }
                        }}
                    >
                        Cancel
                    </Button>
                    <Button
                        onClick={handleCreateProject}
                        variant="contained"
                        sx={{
                            background: 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)',
                            fontWeight: 700,
                            px: 4,
                            borderRadius: '10px',
                            boxShadow: '0 4px 12px rgba(34, 197, 94, 0.4)',
                            '&:hover': {
                                boxShadow: '0 6px 16px rgba(34, 197, 94, 0.5)'
                            }
                        }}
                    >
                        Create Project
                    </Button>
                </DialogActions>
            </Dialog>

            {/* Assign Permission Dialog */}
            <Dialog
                open={openPermissionDialog}
                onClose={() => setOpenPermissionDialog(false)}
                maxWidth="sm"
                fullWidth
                PaperProps={{
                    sx: {
                        borderRadius: '24px',
                        background: 'linear-gradient(135deg, #1e293b 0%, #0f172a 100%)',
                        border: '1px solid rgba(168, 85, 247, 0.2)',
                        boxShadow: '0 24px 48px rgba(0, 0, 0, 0.5)'
                    }
                }}
            >
                <DialogTitle sx={{
                    background: 'linear-gradient(135deg, #a855f7 0%, #9333ea 100%)',
                    color: 'white',
                    fontWeight: 800,
                    fontSize: '1.5rem',
                    py: 3
                }}>
                    Assign Permission
                </DialogTitle>
                <DialogContent sx={{ pt: 4, pb: 2 }}>
                    <Stack spacing={3}>
                        <FormControl fullWidth>
                            <InputLabel sx={{ color: '#94a3b8', fontWeight: 600 }}>Select User</InputLabel>
                            <Select
                                value={newPermission.user_id}
                                onChange={(e) => setNewPermission({ ...newPermission, user_id: e.target.value })}
                                sx={{
                                    color: 'white',
                                    borderRadius: '12px',
                                    '& .MuiOutlinedInput-notchedOutline': { borderColor: 'rgba(148, 163, 184, 0.2)' },
                                    '&:hover .MuiOutlinedInput-notchedOutline': { borderColor: '#a855f7' },
                                    '&.Mui-focused .MuiOutlinedInput-notchedOutline': { borderColor: '#a855f7', borderWidth: 2 }
                                }}
                            >
                                {users.map((user) => (
                                    <MenuItem key={user.id} value={user.id}>{user.username}</MenuItem>
                                ))}
                            </Select>
                        </FormControl>
                        <FormControl fullWidth>
                            <InputLabel sx={{ color: '#94a3b8', fontWeight: 600 }}>Select Project</InputLabel>
                            <Select
                                value={newPermission.project_id}
                                onChange={(e) => setNewPermission({ ...newPermission, project_id: e.target.value })}
                                sx={{
                                    color: 'white',
                                    borderRadius: '12px',
                                    '& .MuiOutlinedInput-notchedOutline': { borderColor: 'rgba(148, 163, 184, 0.2)' },
                                    '&:hover .MuiOutlinedInput-notchedOutline': { borderColor: '#a855f7' },
                                    '&.Mui-focused .MuiOutlinedInput-notchedOutline': { borderColor: '#a855f7', borderWidth: 2 }
                                }}
                            >
                                {projects.map((project) => (
                                    <MenuItem key={project.id} value={project.id}>{project.project_name}</MenuItem>
                                ))}
                            </Select>
                        </FormControl>
                        <FormControl fullWidth>
                            <InputLabel sx={{ color: '#94a3b8', fontWeight: 600 }}>Select Role</InputLabel>
                            <Select
                                value={newPermission.role}
                                onChange={(e) => setNewPermission({ ...newPermission, role: e.target.value })}
                                sx={{
                                    color: 'white',
                                    borderRadius: '12px',
                                    '& .MuiOutlinedInput-notchedOutline': { borderColor: 'rgba(148, 163, 184, 0.2)' },
                                    '&:hover .MuiOutlinedInput-notchedOutline': { borderColor: '#a855f7' },
                                    '&.Mui-focused .MuiOutlinedInput-notchedOutline': { borderColor: '#a855f7', borderWidth: 2 }
                                }}
                            >
                                <MenuItem value="viewer">Viewer (Read Only)</MenuItem>
                                <MenuItem value="editor">Editor (Can Upload & Edit)</MenuItem>
                                <MenuItem value="admin">Admin (Full Control)</MenuItem>
                            </Select>
                        </FormControl>
                    </Stack>
                </DialogContent>
                <DialogActions sx={{ p: 3, gap: 2 }}>
                    <Button
                        onClick={() => setOpenPermissionDialog(false)}
                        sx={{
                            color: '#94a3b8',
                            fontWeight: 600,
                            px: 3,
                            borderRadius: '10px',
                            '&:hover': { bgcolor: 'rgba(148, 163, 184, 0.1)' }
                        }}
                    >
                        Cancel
                    </Button>
                    <Button
                        onClick={handleAssignPermission}
                        variant="contained"
                        sx={{
                            background: 'linear-gradient(135deg, #a855f7 0%, #9333ea 100%)',
                            fontWeight: 700,
                            px: 4,
                            borderRadius: '10px',
                            boxShadow: '0 4px 12px rgba(168, 85, 247, 0.4)',
                            '&:hover': {
                                boxShadow: '0 6px 16px rgba(168, 85, 247, 0.5)'
                            }
                        }}
                    >
                        Assign Permission
                    </Button>
                </DialogActions>
            </Dialog>

            {/* Add Admin Dialog */}
            <Dialog
                open={openAdminDialog}
                onClose={() => setOpenAdminDialog(false)}
                maxWidth="sm"
                fullWidth
                PaperProps={{
                    sx: {
                        borderRadius: '24px',
                        background: 'linear-gradient(135deg, #1e293b 0%, #0f172a 100%)',
                        border: '1px solid rgba(234, 179, 8, 0.2)',
                        boxShadow: '0 24px 48px rgba(0, 0, 0, 0.5)'
                    }
                }}
            >
                <DialogTitle sx={{
                    background: 'linear-gradient(135deg, #eab308 0%, #ca8a04 100%)',
                    color: 'white',
                    fontWeight: 800,
                    fontSize: '1.5rem',
                    py: 3
                }}>
                    Add New Admin
                </DialogTitle>
                <DialogContent sx={{ pt: 4, pb: 2 }}>
                    <Stack spacing={3}>
                        <TextField
                            label="Username"
                            fullWidth
                            value={newAdmin.username}
                            onChange={(e) => setNewAdmin({ ...newAdmin, username: e.target.value })}
                            sx={{
                                '& .MuiInputLabel-root': { color: '#94a3b8', fontWeight: 600 },
                                '& .MuiOutlinedInput-root': {
                                    color: 'white',
                                    borderRadius: '12px',
                                    '& fieldset': { borderColor: 'rgba(148, 163, 184, 0.2)' },
                                    '&:hover fieldset': { borderColor: '#eab308' },
                                    '&.Mui-focused fieldset': { borderColor: '#eab308', borderWidth: 2 }
                                }
                            }}
                        />
                        <TextField
                            label="Email"
                            type="email"
                            fullWidth
                            value={newAdmin.email}
                            onChange={(e) => setNewAdmin({ ...newAdmin, email: e.target.value })}
                            sx={{
                                '& .MuiInputLabel-root': { color: '#94a3b8', fontWeight: 600 },
                                '& .MuiOutlinedInput-root': {
                                    color: 'white',
                                    borderRadius: '12px',
                                    '& fieldset': { borderColor: 'rgba(148, 163, 184, 0.2)' },
                                    '&:hover fieldset': { borderColor: '#eab308' },
                                    '&.Mui-focused fieldset': { borderColor: '#eab308', borderWidth: 2 }
                                }
                            }}
                        />
                        <TextField
                            label="Password"
                            type="password"
                            fullWidth
                            value={newAdmin.password}
                            onChange={(e) => setNewAdmin({ ...newAdmin, password: e.target.value })}
                            sx={{
                                '& .MuiInputLabel-root': { color: '#94a3b8', fontWeight: 600 },
                                '& .MuiOutlinedInput-root': {
                                    color: 'white',
                                    borderRadius: '12px',
                                    '& fieldset': { borderColor: 'rgba(148, 163, 184, 0.2)' },
                                    '&:hover fieldset': { borderColor: '#eab308' },
                                    '&.Mui-focused fieldset': { borderColor: '#eab308', borderWidth: 2 }
                                }
                            }}
                        />
                    </Stack>
                </DialogContent>
                <DialogActions sx={{ p: 3, gap: 2 }}>
                    <Button
                        onClick={() => setOpenAdminDialog(false)}
                        sx={{
                            color: '#94a3b8',
                            fontWeight: 600,
                            px: 3,
                            borderRadius: '10px',
                            '&:hover': { bgcolor: 'rgba(148, 163, 184, 0.1)' }
                        }}
                    >
                        Cancel
                    </Button>
                    <Button
                        onClick={handleCreateAdmin}
                        variant="contained"
                        sx={{
                            background: 'linear-gradient(135deg, #eab308 0%, #ca8a04 100%)',
                            fontWeight: 700,
                            px: 4,
                            borderRadius: '10px',
                            boxShadow: '0 4px 12px rgba(234, 179, 8, 0.4)',
                            '&:hover': {
                                boxShadow: '0 6px 16px rgba(234, 179, 8, 0.5)'
                            }
                        }}
                    >
                        Add Admin
                    </Button>
                </DialogActions>
            </Dialog>

            {/* Snackbar for notifications */}
            <Snackbar
                open={snackbar.open}
                autoHideDuration={4000}
                onClose={() => setSnackbar({ ...snackbar, open: false })}
                anchorOrigin={{ vertical: 'top', horizontal: 'right' }}
            >
                <Alert
                    severity={snackbar.severity}
                    sx={{
                        width: '100%',
                        borderRadius: '12px',
                        fontWeight: 600,
                        boxShadow: '0 8px 24px rgba(0, 0, 0, 0.3)'
                    }}
                >
                    {snackbar.message}
                </Alert>
            </Snackbar>
        </Box>
    );
};

export default AdminDashboard;
