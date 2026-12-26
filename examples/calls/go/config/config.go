package config

type Config struct {
	Table string `env:"TABLE,required"`
}
