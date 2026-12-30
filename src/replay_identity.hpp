#pragma once
#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <future>
#include <optional>
#include <stdexcept>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

namespace skullgirls {

// The sidecar's Version is descriptive. Neither the .rnd codec version nor
// the RCREPLAY trailer version changes when a build or archive changes.
inline constexpr std::string_view legacy_replay_version = "rough-cut-replay-1";
inline constexpr std::string_view replay_version_prefix = "rough-cut-replay-1+";
inline constexpr auto unverified_replay_version = "rough-cut-replay-1+unverified";

inline bool replay_hex_id(std::string_view id) {
    return id.size()==16 && id.find_first_not_of("0123456789abcdef")==id.npos;
}

enum class ReplayCompatibility { same, build, data, both, legacy, external, unknown };
inline ReplayCompatibility compare_replay_version(std::string_view recorded,std::string_view local) {
    using Result=ReplayCompatibility;
    if(recorded==legacy_replay_version)return Result::legacy;
    if(recorded.empty())return Result::unknown;
    const auto prefix=replay_version_prefix.size();
    if(recorded.substr(0,prefix)!=replay_version_prefix)return Result::external;
    const auto valid=[&](std::string_view text) {
        return text.size()==prefix+33 && text.substr(0,prefix)==replay_version_prefix &&
            text[prefix+16]=='.' && replay_hex_id(text.substr(prefix,16)) && replay_hex_id(text.substr(prefix+17));
    };
    if(!valid(recorded)||!valid(local))return Result::unknown;
    const bool build=recorded.substr(prefix,16)!=local.substr(prefix,16);
    const bool data=recorded.substr(prefix+17)!=local.substr(prefix+17);
    return build ? (data?Result::both:Result::build) : (data?Result::data:Result::same);
}

class ReplayIdentity {
    // Hash the archives carrying fight scripts, stage geometry, palettes,
    // rules and settings. Exclude textures, art, sound and story archives.
    inline static constexpr std::array<const char*,5> files{
        "characters-foits.gfs","core.gfs","sprites.gfs","stages.gfs","ui.gfs"};
    using Stamps=std::array<std::pair<std::uintmax_t,std::filesystem::file_time_type>,files.size()>;
    static Stamps inspect(const std::filesystem::path& root) {
        Stamps result{};
        for(std::size_t i=0;i<files.size();++i) {
            const auto path=root/files[i];
            if(!std::filesystem::is_regular_file(path))throw std::runtime_error("Missing replay data");
            result[i]={std::filesystem::file_size(path),std::filesystem::last_write_time(path)};
        }
        return result;
    }
    static std::string fingerprint(const std::filesystem::path& root,const Stamps& stamps) {
        // FNV-1a is an advisory content label, never an authenticity check.
        // Only canonical filenames, little-endian sizes and actual bytes enter it.
        std::uint64_t h=14695981039346656037ull;
        const auto add=[&](unsigned char b){h=(h^b)*1099511628211ull;};
        std::vector<char> buffer(256*1024);
        for(std::size_t i=0;i<files.size();++i) {
            for(auto c:std::string_view(files[i]))add(static_cast<unsigned char>(c));
            const auto size=std::uint64_t(stamps[i].first);
            for(unsigned n=0;n<8;++n)add(static_cast<unsigned char>(size>>(n*8)));
            std::ifstream in(root/files[i],std::ios::binary);
            std::uint64_t count=0;
            while(in) {
                in.read(buffer.data(),std::streamsize(buffer.size()));
                const auto length=in.gcount();
                for(std::streamsize j=0;j<length;++j)add(static_cast<unsigned char>(buffer[std::size_t(j)]));
                count+=std::uint64_t(length);
            }
            if(in.bad()||!in.eof()||count!=size)throw std::runtime_error("Cannot read replay data");
        }
        if(inspect(root)!=stamps)throw std::runtime_error("Replay data changed during inspection");
        std::string result(16,'0');
        for(auto it=result.rbegin();it!=result.rend();++it,h>>=4)*it="0123456789abcdef"[h&15];
        return result;
    }
    std::string source_,version_=unverified_replay_version;
    std::filesystem::path root_;
    std::optional<Stamps> stamps_;
    std::future<std::string> pending_;
    void invalidate() {
        pending_={};stamps_.reset();version_=unverified_replay_version;
    }
public:
    explicit ReplayIdentity(std::string_view source):source_(source.substr(0,16)) {}
    const std::string& version()const{return version_;}

    // Start one background read after application setup. Neither the worker
    // nor its cache is part of a rollback snapshot or a save retry.
    void prepare(const std::filesystem::path& directory) {
        if(!replay_hex_id(source_)||directory.empty()){invalidate();return;}
        try {
            const auto root=std::filesystem::absolute(directory).lexically_normal();
            const auto stamps=inspect(root);
            if(root==root_&&stamps_&&*stamps_==stamps)return;
            invalidate();
            root_=root;stamps_=stamps;
            pending_=std::async(std::launch::async,[root,stamps]{return fingerprint(root,stamps);});
        }catch(const std::exception&){invalidate();}
    }
    // Check freshness on entry to a round or the chooser, never on paint.
    // Failure to identify a build must not prevent recording or playback.
    void resolve(const std::filesystem::path& directory) {
        prepare(directory);
        if(pending_.valid()) {
            try {version_=std::string(replay_version_prefix)+source_+"."+pending_.get();}
            catch(const std::exception&){invalidate();}
        }
    }
};

} // namespace skullgirls
