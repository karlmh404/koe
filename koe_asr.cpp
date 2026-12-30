#include <sherpa-onnx/c-api/c-api.h>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

int main(int argc, char **argv) {
    if (argc != 2) return 1;

    const std::string model = argv[1];
    const auto encoder = model + "/encoder.int8.onnx";
    const auto decoder = model + "/decoder.int8.onnx";
    const auto joiner = model + "/joiner.int8.onnx";
    const auto tokens = model + "/tokens.txt";
    const auto provider = "cpu:" + model + "/ort.config";

    SherpaOnnxOfflineRecognizerConfig config{};

    config.feat_config.sample_rate = 16000;
    config.feat_config.feature_dim = 80;
    config.model_config.transducer.encoder = encoder.c_str();
    config.model_config.transducer.decoder = decoder.c_str();
    config.model_config.transducer.joiner = joiner.c_str();
    config.model_config.tokens = tokens.c_str();
    config.model_config.provider = provider.c_str();
    config.model_config.model_type = "nemo_transducer";
    config.model_config.num_threads = 4;
    config.decoding_method = "greedy_search";

    std::cerr << "Initializing native C API..." << std::endl;

    const auto *recognizer =
        SherpaOnnxCreateOfflineRecognizer(&config);

    if (!recognizer) return 1;

    std::cout << "READY" << std::endl;

    while (true) {
        uint32_t count = 0;

        if (!std::cin.read(
                reinterpret_cast<char*>(&count), sizeof(count)))
            break;

        if (!count) break;
        if (count > 16000 * 120) return 2;

        std::vector<int16_t> pcm(count);

        if (!std::cin.read(
                reinterpret_cast<char*>(pcm.data()),
                count * sizeof(int16_t)))
            return 2;

        std::vector<float> audio(count);

        for (size_t i = 0; i < count; ++i)
            audio[i] = pcm[i] / 32768.0f;

        const auto *stream =
            SherpaOnnxCreateOfflineStream(recognizer);

        if (!stream) return 3;

        SherpaOnnxAcceptWaveformOffline(
            stream, 16000, audio.data(), audio.size());

        SherpaOnnxDecodeOfflineStream(recognizer, stream);

        const auto *result =
            SherpaOnnxGetOfflineStreamResult(stream);

        if (!result) {
            SherpaOnnxDestroyOfflineStream(stream);
            SherpaOnnxDestroyOfflineRecognizer(recognizer);
            return 4;
        }

        std::string text = result->text ? result->text : "";

        std::replace(text.begin(), text.end(), '\n', ' ');
        std::replace(text.begin(), text.end(), '\r', ' ');

        std::cout << "OK\t" << text << std::endl;

        SherpaOnnxDestroyOfflineRecognizerResult(result);
        SherpaOnnxDestroyOfflineStream(stream);
    }

    SherpaOnnxDestroyOfflineRecognizer(recognizer);
    return 0;
}
