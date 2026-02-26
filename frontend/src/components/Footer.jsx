import { Box, Container, Typography, Link as MuiLink, Divider } from '@mui/material';
import CameraAltIcon from '@mui/icons-material/CameraAlt';

const Footer = () => {
  return (
    <Box
      component="footer"
      sx={{
        bgcolor: 'grey.900',
        color: 'grey.300',
        py: 6,
        mt: 'auto',
      }}
    >
      <Container maxWidth="lg">
        <Box sx={{ display: 'flex', flexDirection: { xs: 'column', md: 'row' }, justifyContent: 'space-between', gap: 4 }}>
          <Box>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
              <CameraAltIcon sx={{ mr: 1, fontSize: 28 }} />
              <Typography variant="h6" color="white">
                PhotoStudio
              </Typography>
            </Box>
            <Typography variant="body2">
              Профессиональная система управления съёмками
            </Typography>
          </Box>

          <Box>
            <Typography variant="subtitle2" color="white" gutterBottom>
              Навигация
            </Typography>
            <MuiLink href="/" color="inherit" underline="hover" display="block" mb={1}>
              Главная
            </MuiLink>
            <MuiLink href="/portfolio" color="inherit" underline="hover" display="block" mb={1}>
              Портфолио
            </MuiLink>
          </Box>

          <Box>
            <Typography variant="subtitle2" color="white" gutterBottom>
              Контакты
            </Typography>
            <Typography variant="body2">Email: info@photostudio.ru</Typography>
            <Typography variant="body2">Тел: +7 (999) 123-45-67</Typography>
          </Box>
        </Box>

        <Divider sx={{ my: 4, borderColor: 'grey.700' }} />

        <Typography variant="body2" align="center" color="grey.500">
          © {new Date().getFullYear()} PhotoStudio. Курсовой проект. Все права защищены.
        </Typography>
      </Container>
    </Box>
  );
};

export default Footer;
