import { Container, Typography, Box, Button, Grid, Card, CardContent, CardActions } from '@mui/material';
import { Link } from 'react-router-dom';
import CameraAltIcon from '@mui/icons-material/CameraAlt';
import EventIcon from '@mui/icons-material/Event';
import PhotoLibraryIcon from '@mui/icons-material/PhotoLibrary';
import SecurityIcon from '@mui/icons-material/Security';

const HomePage = () => {
  return (
    <div>
      {/* Hero Section */}
      <Box className="hero-section">
        <Container maxWidth="md">
          <CameraAltIcon sx={{ fontSize: 80, mb: 2 }} />
          <Typography variant="h2" component="h1" gutterBottom>
            Профессиональная фотосъёмка
          </Typography>
          <Typography variant="h5" paragraph>
            Закажите съёмку у профессионального фотографа
          </Typography>
          <Box sx={{ mt: 4, display: 'flex', gap: 2, justifyContent: 'center' }}>
            <Button
              variant="contained"
              size="large"
              component={Link}
              to="/portfolio"
              sx={{ px: 4, py: 1.5 }}
            >
              Смотреть портфолио
            </Button>
            <Button
              variant="outlined"
              size="large"
              component={Link}
              to="/booking/507f1f77bcf86cd799439011"
              sx={{ px: 4, py: 1.5, color: 'white', borderColor: 'white' }}
            >
              Забронировать
            </Button>
          </Box>
        </Container>
      </Box>

      {/* Features Section */}
      <Container maxWidth="lg" sx={{ py: 8 }}>
        <Typography variant="h3" align="center" gutterBottom>
          Преимущества
        </Typography>
        <Typography variant="h6" align="center" color="text.secondary" paragraph sx={{ mb: 6 }}>
          Почему клиенты выбирают нас
        </Typography>

        <Grid container spacing={4}>
          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
              <CardContent sx={{ flexGrow: 1, textAlign: 'center' }}>
                <CameraAltIcon sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  Профессионализм
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Многолетний опыт и портфолио из сотен успешных съёмок
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
              <CardContent sx={{ flexGrow: 1, textAlign: 'center' }}>
                <EventIcon sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  Онлайн-бронирование
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Удобная система записи на съёмку в любое удобное время
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
              <CardContent sx={{ flexGrow: 1, textAlign: 'center' }}>
                <PhotoLibraryIcon sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  Готовые фото
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Быстрая обработка и удобные альбомы для просмотра
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
              <CardContent sx={{ flexGrow: 1, textAlign: 'center' }}>
                <SecurityIcon sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  Конфиденциальность
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Приватные альбомы и защита персональных данных
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </Container>

      {/* CTA Section */}
      <Box
        sx={{
          bgcolor: 'primary.main',
          color: 'white',
          py: 6,
          textAlign: 'center',
        }}
      >
        <Container maxWidth="md">
          <Typography variant="h4" gutterBottom>
            Готовы заказать съёмку?
          </Typography>
          <Typography variant="h6" paragraph sx={{ opacity: 0.9 }}>
            Зарегистрируйтесь и забронируйте удобное время прямо сейчас
          </Typography>
          <Button
            variant="contained"
            size="large"
            component={Link}
            to="/register"
            sx={{ bgcolor: 'white', color: 'primary.main', px: 4, py: 1.5, mt: 2 }}
          >
            Зарегистрироваться
          </Button>
        </Container>
      </Box>
    </div>
  );
};

export default HomePage;
