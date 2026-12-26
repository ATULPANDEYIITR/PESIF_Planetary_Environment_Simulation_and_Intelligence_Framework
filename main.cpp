#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <exception>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>

namespace {
constexpr double kPreindustrialCo2Ppm = 280.0;
constexpr double kCo2PerPpmGtCo2 = 7.81;

struct Config {
    int start_year = 2025;
    int years = 30;
    double emissions = 40.0;
    double growth_rate = -0.02;
    double initial_co2 = 420.0;
    double initial_temperature = 1.2;
    double sink_fraction = 0.015;
    double sensitivity = 3.0;
    double temperature_response = 0.05;
};

void print_usage(std::ostream& output) {
    output << "PESIF C++17 illustrative scenario runner\n"
           << "Usage: pesif-cpp [options]\n"
           << "  --start-year N          First simulated year (default: 2025)\n"
           << "  --years N               Projection horizon, 1..500 (default: 30)\n"
           << "  --emissions VALUE       Initial annual emissions in GtCO2 (default: 40)\n"
           << "  --growth-rate VALUE    Annual emissions growth, -1..1 (default: -0.02)\n"
           << "  --initial-co2 VALUE    Initial CO2 concentration in ppm (default: 420)\n"
           << "  --initial-temperature VALUE  Initial anomaly in deg C (default: 1.2)\n"
           << "  --sink-fraction VALUE  Fraction of excess CO2 removed annually (default: 0.015)\n"
           << "  --sensitivity VALUE    Equilibrium sensitivity in deg C (default: 3)\n"
           << "  --temperature-response VALUE  Annual adjustment fraction (default: 0.05)\n"
           << "  --help                 Show this message\n"
           << "Output is CSV. This is an educational model, not a validated forecast.\n";
}

double parse_double(const std::string& raw, const std::string& option) {
    std::size_t consumed = 0;
    double value = 0.0;
    try {
        value = std::stod(raw, &consumed);
    } catch (const std::exception&) {
        throw std::invalid_argument(option + " requires a numeric value");
    }
    if (consumed != raw.size() || !std::isfinite(value)) {
        throw std::invalid_argument(option + " requires a finite numeric value");
    }
    return value;
}

int parse_int(const std::string& raw, const std::string& option) {
    std::size_t consumed = 0;
    int value = 0;
    try {
        value = std::stoi(raw, &consumed);
    } catch (const std::exception&) {
        throw std::invalid_argument(option + " requires an integer value");
    }
    if (consumed != raw.size()) {
        throw std::invalid_argument(option + " requires an integer value");
    }
    return value;
}

Config parse_arguments(int argc, char* argv[]) {
    Config config;
    for (int index = 1; index < argc; ++index) {
        const std::string option(argv[index]);
        if (option == "--help") {
            print_usage(std::cout);
            std::exit(0);
        }
        if (index + 1 >= argc) {
            throw std::invalid_argument("missing value for " + option);
        }
        const std::string value(argv[++index]);
        if (option == "--start-year") config.start_year = parse_int(value, option);
        else if (option == "--years") config.years = parse_int(value, option);
        else if (option == "--emissions") config.emissions = parse_double(value, option);
        else if (option == "--growth-rate") config.growth_rate = parse_double(value, option);
        else if (option == "--initial-co2") config.initial_co2 = parse_double(value, option);
        else if (option == "--initial-temperature") config.initial_temperature = parse_double(value, option);
        else if (option == "--sink-fraction") config.sink_fraction = parse_double(value, option);
        else if (option == "--sensitivity") config.sensitivity = parse_double(value, option);
        else if (option == "--temperature-response") config.temperature_response = parse_double(value, option);
        else throw std::invalid_argument("unknown option: " + option);
    }

    if (config.years < 1 || config.years > 500) throw std::invalid_argument("--years must be between 1 and 500");
    if (config.start_year < 0 || config.start_year > 9999 - (config.years - 1)) {
        throw std::invalid_argument("--start-year is outside the supported calendar range");
    }
    if (config.emissions < 0.0) throw std::invalid_argument("--emissions must be non-negative");
    if (config.growth_rate < -1.0 || config.growth_rate > 1.0) throw std::invalid_argument("--growth-rate must be between -1 and 1");
    if (config.initial_co2 < kPreindustrialCo2Ppm) throw std::invalid_argument("--initial-co2 must be at least 280 ppm");
    if (config.initial_temperature < -5.0 || config.initial_temperature > 20.0) throw std::invalid_argument("--initial-temperature must be between -5 and 20");
    if (config.sink_fraction < 0.0 || config.sink_fraction >= 1.0) throw std::invalid_argument("--sink-fraction must be in [0, 1)");
    if (config.sensitivity <= 0.0 || config.sensitivity > 10.0) throw std::invalid_argument("--sensitivity must be in (0, 10]");
    if (config.temperature_response <= 0.0 || config.temperature_response > 1.0) throw std::invalid_argument("--temperature-response must be in (0, 1]");
    return config;
}

void run(const Config& config) {
    double co2 = config.initial_co2;
    double temperature = config.initial_temperature;
    std::cout << "year,emissions_gtco2,co2_ppm,temperature_anomaly_c\n";
    std::cout << std::fixed << std::setprecision(4);

    for (int offset = 0; offset < config.years; ++offset) {
        const double emissions = config.emissions * std::pow(1.0 + config.growth_rate, static_cast<double>(offset));
        const double sink = std::max(co2 - kPreindustrialCo2Ppm, 0.0) * kCo2PerPpmGtCo2 * config.sink_fraction;
        co2 = std::max(kPreindustrialCo2Ppm, co2 + (emissions - sink) / kCo2PerPpmGtCo2);
        const double equilibrium = config.sensitivity * std::log2(co2 / kPreindustrialCo2Ppm);
        temperature += config.temperature_response * (equilibrium - temperature);
        if (!std::isfinite(emissions) || !std::isfinite(co2) || !std::isfinite(temperature)) {
            throw std::runtime_error("simulation produced a non-finite result");
        }
        std::cout << config.start_year + offset << ',' << emissions << ',' << co2 << ',' << temperature << '\n';
    }
}
}  // namespace

int main(int argc, char* argv[]) {
    try {
        const Config config = parse_arguments(argc, argv);
        run(config);
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "pesif-cpp: error: " << error.what() << '\n';
        std::cerr << "Run 'pesif-cpp --help' for usage.\n";
        return 2;
    }
}
