import React from 'react';
import { Box, Button, Container, Typography, AppBar, Toolbar, Stack, IconButton } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import SecurityIcon from '@mui/icons-material/Security';
import ArrowForwardIcon from '@mui/icons-material/ArrowForward';
import SpeedIcon from '@mui/icons-material/Speed';
import CloudSyncIcon from '@mui/icons-material/CloudSync';
import PrecisionManufacturingIcon from '@mui/icons-material/PrecisionManufacturing';
import LinkedInIcon from '@mui/icons-material/LinkedIn';
import TwitterIcon from '@mui/icons-material/Twitter';
import GitHubIcon from '@mui/icons-material/GitHub';
import steelBg from '../assets/steel-structure.png';

const Landing: React.FC = () => {
    const navigate = useNavigate();

    const scrollToSection = (id: string) => {
        const element = document.getElementById(id);
        if (element) {
            element.scrollIntoView({ behavior: 'smooth' });
        }
    };

    return (
        <Box sx={{
            minHeight: '100vh',
            bgcolor: '#0f172a',
            color: 'white',
            overflowX: 'hidden',
            display: 'flex',
            flexDirection: 'column'
        }}>
            {/* Navigation Bar */}
            <AppBar position="fixed" color="transparent" elevation={0} sx={{ py: 2, backdropFilter: 'blur(10px)', bgcolor: 'rgba(15, 23, 42, 0.8)' }}>
                <Container maxWidth="lg">
                    <Toolbar disableGutters sx={{ justifyContent: 'space-between' }}>
                        {/* Logo */}
                        <Stack direction="row" alignItems="center" spacing={1.5} sx={{ cursor: 'pointer' }} onClick={() => scrollToSection('home')}>
                            <SecurityIcon sx={{ fontSize: 32, color: 'white' }} />
                            <Typography variant="h6" fontWeight={700} sx={{ letterSpacing: 1 }}>
                                STEELFLOW
                            </Typography>
                        </Stack>

                        {/* Nav Links */}
                        <Stack direction="row" spacing={5} alignItems="center" sx={{ display: { xs: 'none', md: 'flex' } }}>
                            <Typography
                                sx={navLinkStyle('#60a5fa')}
                                onClick={() => scrollToSection('home')}
                            >
                                HOME
                            </Typography>
                            <Typography
                                sx={navLinkStyle('#cbd5e1')}
                                onClick={() => scrollToSection('about')}
                            >
                                ABOUT
                            </Typography>
                            <Typography
                                sx={navLinkStyle('#cbd5e1')}
                                onClick={() => navigate('/login')}
                            >
                                LOGIN
                            </Typography>
                            <Typography
                                sx={navLinkStyle('#cbd5e1')}
                                onClick={() => navigate('/login', { state: { isRegister: true } })}
                            >
                                REGISTER
                            </Typography>
                        </Stack>
                    </Toolbar>
                </Container>
            </AppBar>

            {/* Hero Section */}
            <Box id="home" sx={{ pt: 16, pb: 10, minHeight: '100vh', display: 'flex', alignItems: 'center' }}>
                <Container maxWidth="lg">
                    <Box sx={{
                        display: 'grid',
                        gridTemplateColumns: { xs: '1fr', md: '1.2fr 0.8fr' },
                        gap: 10,
                        alignItems: 'center'
                    }}>
                        {/* Left Content */}
                        <Box>
                            <Typography variant="h1" fontWeight={900} sx={{
                                mb: 4,
                                fontSize: { xs: '3.5rem', md: '5rem' },
                                lineHeight: 1.1,
                                letterSpacing: '-0.02em',
                                background: 'linear-gradient(to right bottom, #ffffff, #94a3b8)',
                                backgroundClip: 'text',
                                textFillColor: 'transparent',
                                filter: 'drop-shadow(0px 2px 20px rgba(255,255,255,0.1))'
                            }}>
                                Advanced Steel <br />
                                <Box component="span" sx={{ color: '#3b82f6', background: 'linear-gradient(to right, #60a5fa, #3b82f6)', backgroundClip: 'text', textFillColor: 'transparent' }}>
                                    Workflow Automation
                                </Box>
                            </Typography>

                            <Typography variant="h5" sx={{
                                mb: 6,
                                color: '#e2e8f0',
                                fontWeight: 400,
                                maxWidth: 600,
                                lineHeight: 1.8,
                                fontSize: { xs: '1.2rem', md: '1.5rem' },
                                textShadow: '0 2px 10px rgba(0,0,0,0.3)'
                            }}>
                                Secure your engineering assets using intelligent parsing and ISO-standard extraction.
                                High-speed processing meets military-grade accuracy.
                            </Typography>

                            <Button
                                variant="contained"
                                size="large"
                                onClick={() => navigate('/role-selection')}
                                endIcon={<ArrowForwardIcon />}
                                sx={{
                                    py: 2,
                                    px: 6,
                                    fontSize: '1.2rem',
                                    borderRadius: 2,
                                    fontWeight: 700,
                                    letterSpacing: '0.02em',
                                    bgcolor: '#2563eb',
                                    boxShadow: '0 4px 20px rgba(37, 99, 235, 0.4)',
                                    '&:hover': {
                                        bgcolor: '#1d4ed8',
                                        transform: 'translateY(-2px)',
                                        boxShadow: '0 8px 25px rgba(37, 99, 235, 0.5)'
                                    },
                                    textTransform: 'none'
                                }}
                            >
                                Get Started
                            </Button>
                        </Box>

                        {/* Right Image/Card */}
                        <Box sx={{ position: 'relative' }}>
                            <Box sx={{
                                position: 'absolute',
                                top: -20, right: -20, bottom: -20, left: -20,
                                background: 'radial-gradient(circle, rgba(59,130,246,0.15) 0%, rgba(15,23,42,0) 70%)',
                                zIndex: 0,
                            }} />

                            <Box sx={{
                                position: 'relative',
                                zIndex: 1,
                                borderRadius: 4,
                                overflow: 'hidden',
                                boxShadow: '0 20px 40px rgba(0,0,0,0.4)',
                                border: '1px solid rgba(255,255,255,0.1)',
                                height: 400,
                            }}>
                                <img
                                    src={steelBg}
                                    alt="Dashboard Preview"
                                    style={{
                                        width: '100%',
                                        height: '100%',
                                        objectFit: 'cover',
                                        filter: 'brightness(0.9) contrast(1.1)'
                                    }}
                                />
                                <Box sx={{
                                    position: 'absolute',
                                    top: 0, left: 0, right: 0, bottom: 0,
                                    background: 'linear-gradient(to top, rgba(15,23,42,0.8), transparent)',
                                }} />
                                <Box sx={{
                                    position: 'absolute',
                                    bottom: 20, left: 20, right: 20,
                                    p: 2,
                                    bgcolor: 'rgba(15, 23, 42, 0.8)',
                                    backdropFilter: 'blur(10px)',
                                    borderRadius: 2,
                                    border: '1px solid rgba(255,255,255,0.1)'
                                }}>
                                    <Stack direction="row" alignItems="center" spacing={2}>
                                        <Box sx={{ width: 12, height: 12, borderRadius: '50%', bgcolor: '#ef4444' }} />
                                        <Box sx={{ width: 12, height: 12, borderRadius: '50%', bgcolor: '#eab308' }} />
                                        <Box sx={{ width: 12, height: 12, borderRadius: '50%', bgcolor: '#22c55e' }} />
                                        <Box sx={{ flex: 1 }} />
                                        <Typography variant="caption" sx={{ color: '#94a3b8', fontFamily: 'monospace' }}>
                                            STATUS: ACTIVE
                                        </Typography>
                                    </Stack>
                                </Box>
                            </Box>
                        </Box>
                    </Box>
                </Container>
            </Box>

            {/* About / Features Section */}
            <Box id="about" sx={{ py: 12, bgcolor: '#1e293b' }}>
                <Container maxWidth="lg">
                    <Box sx={{ textAlign: 'center', mb: 10 }}>
                        <Typography variant="h6" sx={{ color: '#3b82f6', fontWeight: 700, letterSpacing: 2, mb: 1 }}>
                            SYSTEM CAPABILITIES
                        </Typography>
                        <Typography variant="h2" sx={{ fontWeight: 800 }}>
                            Why Choose SteelFlow?
                        </Typography>
                    </Box>

                    <Stack direction={{ xs: 'column', md: 'row' }} spacing={4} alignItems="stretch">
                        <FeatureCard
                            icon={<PrecisionManufacturingIcon sx={{ fontSize: 40, color: '#3b82f6' }} />}
                            title="Intelligent Extraction"
                            description="Automatically parse complex PDF and CAD drawings to extract critical engineering data with zero manual intervention."
                        />
                        <FeatureCard
                            icon={<SpeedIcon sx={{ fontSize: 40, color: '#eab308' }} />}
                            title="High-Speed Processing"
                            description="Process thousands of drawings in minutes. Our optimized engine ensures your workflow never hits a bottleneck."
                        />
                        <FeatureCard
                            icon={<CloudSyncIcon sx={{ fontSize: 40, color: '#22c55e' }} />}
                            title="Real-Time Sync"
                            description="Keep your entire team aligned. Updates from the field or fabrication shop sync instantly across all dashboards."
                        />
                    </Stack>
                </Container>
            </Box>

            {/* Footer */}
            <Box sx={{ py: 6, bgcolor: '#0f172a', borderTop: '1px solid rgba(255,255,255,0.1)' }}>
                <Container maxWidth="lg">
                    <Stack direction={{ xs: 'column', md: 'row' }} justifyContent="space-between" alignItems="center" spacing={4}>
                        <Box>
                            <Stack direction="row" alignItems="center" spacing={1} mb={1}>
                                <SecurityIcon sx={{ fontSize: 24, color: 'rgba(255,255,255,0.5)' }} />
                                <Typography variant="h6" sx={{ color: 'rgba(255,255,255,0.9)', fontWeight: 700 }}>
                                    STEELFLOW
                                </Typography>
                            </Stack>
                            <Typography variant="body2" sx={{ color: 'rgba(255,255,255,0.5)' }}>
                                © 2026 SteelFlow Automation Systems. All rights reserved.
                            </Typography>
                        </Box>
                        <Stack direction="row" spacing={2}>
                            <SocialButton icon={<LinkedInIcon />} />
                            <SocialButton icon={<TwitterIcon />} />
                            <SocialButton icon={<GitHubIcon />} />
                        </Stack>
                    </Stack>
                </Container>
            </Box>

            {/* Background Tech Mesh */}
            <Box sx={{
                position: 'absolute', top: 0, left: 0, right: 0, bottom: 0,
                backgroundImage: `linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px)`,
                backgroundSize: '50px 50px',
                pointerEvents: 'none', opacity: 0.5, zIndex: 0
            }} />
        </Box>
    );
};

const navLinkStyle = (color: string) => ({
    cursor: 'pointer',
    fontSize: '0.9rem',
    fontWeight: 600,
    letterSpacing: '0.05em',
    color: color,
    transition: 'all 0.2s',
    '&:hover': { color: 'white', transform: 'translateY(-2px)' }
});

const FeatureCard = ({ icon, title, description }: { icon: React.ReactNode, title: string, description: string }) => (
    <Box sx={{
        flex: 1,
        p: 4,
        height: '100%',
        bgcolor: 'rgba(255,255,255,0.02)',
        border: '1px solid rgba(255,255,255,0.05)',
        borderRadius: 4,
        transition: 'all 0.3s',
        '&:hover': {
            bgcolor: 'rgba(255,255,255,0.05)',
            transform: 'translateY(-5px)',
            borderColor: 'rgba(59,130,246,0.3)'
        }
    }}>
        <Box sx={{ mb: 3 }}>{icon}</Box>
        <Typography variant="h5" sx={{ mb: 2, fontWeight: 700 }}>{title}</Typography>
        <Typography variant="body1" sx={{ color: '#94a3b8', lineHeight: 1.7 }}>
            {description}
        </Typography>
    </Box>
);

const SocialButton = ({ icon }: { icon: React.ReactNode }) => (
    <IconButton sx={{
        color: 'rgba(255,255,255,0.6)',
        transition: 'all 0.2s',
        '&:hover': { color: 'white', bgcolor: 'rgba(255,255,255,0.1)' }
    }}>
        {icon}
    </IconButton>
);

export default Landing;
